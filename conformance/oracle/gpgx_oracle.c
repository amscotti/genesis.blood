/* Headless libretro host for the pinned Genesis Plus GX oracle. */
#define _POSIX_C_SOURCE 200809L

#include "libretro_min.h"

#include <dlfcn.h>
#include <errno.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>

enum { MAX_WIDTH = 512, MAX_HEIGHT = 512, AUDIO_RATE = 44100 };

typedef void (*fn_void)(void);
typedef unsigned (*fn_unsigned)(void);
typedef void (*fn_set_environment)(retro_environment_t);
typedef void (*fn_set_video)(retro_video_refresh_t);
typedef void (*fn_set_audio)(retro_audio_sample_t);
typedef void (*fn_set_audio_batch)(retro_audio_sample_batch_t);
typedef void (*fn_set_input_poll)(retro_input_poll_t);
typedef void (*fn_set_input_state)(retro_input_state_t);
typedef void (*fn_get_system_info)(struct retro_system_info *);
typedef void (*fn_get_system_av_info)(struct retro_system_av_info *);
typedef bool (*fn_load_game)(const struct retro_game_info *);
typedef void (*fn_set_controller)(unsigned, unsigned);

static void *g_core;
static const char *g_system_dir;
static const char *g_save_dir;
static const char *g_region;
static enum retro_pixel_format g_pixel_format = RETRO_PIXEL_FORMAT_0RGB1555;
static uint8_t g_rgb[MAX_WIDTH * MAX_HEIGHT * 3];
static unsigned g_width;
static unsigned g_height;
static int g_have_frame;
static int16_t *g_audio;
static size_t g_audio_frames;
static size_t g_audio_cap;
static uint16_t g_pad[2];
static unsigned g_frame_index;
static unsigned g_press_frame;
static uint16_t g_press_mask;
static int g_press_enabled;
static unsigned g_press2_frame;
static uint16_t g_press2_mask;
static int g_press2_enabled;
static int g_pad_kind;

static void die(const char *msg) {
    fprintf(stderr, "gpgx_oracle: %s\n", msg);
    exit(1);
}

static void die_fmt(const char *fmt, ...) {
    va_list ap;
    va_start(ap, fmt);
    fprintf(stderr, "gpgx_oracle: ");
    vfprintf(stderr, fmt, ap);
    fprintf(stderr, "\n");
    va_end(ap);
    exit(1);
}

static void log_printf(enum retro_log_level level, const char *fmt, ...) {
    (void)level;
    va_list ap;
    va_start(ap, fmt);
    vfprintf(stderr, fmt, ap);
    va_end(ap);
}

static const char *option_value(const char *key) {
    if (strcmp(key, "genesis_plus_gx_system_hw") == 0) {
        return "mega drive / genesis";
    }
    if (strcmp(key, "genesis_plus_gx_region_detect") == 0) {
        return g_region;
    }
    if (strcmp(key, "genesis_plus_gx_overscan") == 0) {
        return "disabled";
    }
    if (strcmp(key, "genesis_plus_gx_blargg_ntsc_filter") == 0) {
        return "disabled";
    }
    if (strcmp(key, "genesis_plus_gx_bios") == 0) {
        return "disabled";
    }
    if (strcmp(key, "genesis_plus_gx_sound_output") == 0) {
        return "stereo";
    }
    if (strcmp(key, "genesis_plus_gx_audio_filter") == 0) {
        return "disabled";
    }
    if (strcmp(key, "genesis_plus_gx_lcd_filter") == 0) {
        return "disabled";
    }
    if (strcmp(key, "genesis_plus_gx_frameskip") == 0) {
        return "disabled";
    }
    if (strcmp(key, "genesis_plus_gx_render") == 0) {
        return "normal";
    }
    return NULL;
}

static bool environment_cb(unsigned cmd, void *data) {
    switch (cmd) {
    case RETRO_ENVIRONMENT_GET_CAN_DUPE:
        *(bool *)data = true;
        return true;
    case RETRO_ENVIRONMENT_SET_PIXEL_FORMAT: {
        enum retro_pixel_format fmt = *(enum retro_pixel_format *)data;
        if (fmt == RETRO_PIXEL_FORMAT_RGB565 || fmt == RETRO_PIXEL_FORMAT_XRGB8888 ||
            fmt == RETRO_PIXEL_FORMAT_0RGB1555) {
            g_pixel_format = fmt;
            return true;
        }
        return false;
    }
    case RETRO_ENVIRONMENT_GET_SYSTEM_DIRECTORY:
        *(const char **)data = g_system_dir;
        return true;
    case RETRO_ENVIRONMENT_GET_SAVE_DIRECTORY:
        *(const char **)data = g_save_dir;
        return true;
    case RETRO_ENVIRONMENT_GET_VARIABLE: {
        struct retro_variable *var = (struct retro_variable *)data;
        var->value = option_value(var->key);
        return var->value != NULL;
    }
    case RETRO_ENVIRONMENT_SET_VARIABLES:
    case RETRO_ENVIRONMENT_GET_VARIABLE_UPDATE:
        if (cmd == RETRO_ENVIRONMENT_GET_VARIABLE_UPDATE) {
            *(bool *)data = false;
        }
        return true;
    case RETRO_ENVIRONMENT_GET_LOG_INTERFACE: {
        struct retro_log_callback *cb = (struct retro_log_callback *)data;
        cb->log = log_printf;
        return true;
    }
    case RETRO_ENVIRONMENT_GET_CORE_OPTIONS_VERSION:
        *(unsigned *)data = 0;
        return true;
    default:
        return false;
    }
}

static uint8_t expand5(unsigned v) {
    return (uint8_t)((v << 3) | (v >> 2));
}

static uint8_t expand6(unsigned v) {
    return (uint8_t)((v << 2) | (v >> 4));
}

static void video_refresh(const void *data, unsigned width, unsigned height, size_t pitch) {
    if (!data) {
        return;
    }
    if (width == 0 || height == 0 || width > MAX_WIDTH || height > MAX_HEIGHT) {
        die_fmt("unsupported frame size %ux%u", width, height);
    }
    g_width = width;
    g_height = height;
    g_have_frame = 1;
    for (unsigned y = 0; y < height; y++) {
        const uint8_t *row = (const uint8_t *)data + y * pitch;
        for (unsigned x = 0; x < width; x++) {
            uint8_t r, g, b;
            if (g_pixel_format == RETRO_PIXEL_FORMAT_XRGB8888) {
                const uint8_t *px = row + x * 4;
                b = px[0];
                g = px[1];
                r = px[2];
            } else {
                uint16_t pix = (uint16_t)(row[x * 2] | (row[x * 2 + 1] << 8));
                if (g_pixel_format == RETRO_PIXEL_FORMAT_RGB565) {
                    r = expand5((pix >> 11) & 0x1F);
                    g = expand6((pix >> 5) & 0x3F);
                    b = expand5(pix & 0x1F);
                } else {
                    r = expand5((pix >> 10) & 0x1F);
                    g = expand5((pix >> 5) & 0x1F);
                    b = expand5(pix & 0x1F);
                }
            }
            size_t o = ((size_t)y * width + x) * 3;
            g_rgb[o] = r;
            g_rgb[o + 1] = g;
            g_rgb[o + 2] = b;
        }
    }
}

static void audio_reserve(size_t extra_frames) {
    size_t need = g_audio_frames + extra_frames;
    if (need <= g_audio_cap) {
        return;
    }
    size_t cap = g_audio_cap ? g_audio_cap : 4096;
    while (cap < need) {
        cap *= 2;
    }
    int16_t *next = (int16_t *)realloc(g_audio, cap * 2 * sizeof(int16_t));
    if (!next) {
        die("out of memory growing audio buffer");
    }
    g_audio = next;
    g_audio_cap = cap;
}

static void audio_sample(int16_t left, int16_t right) {
    audio_reserve(1);
    g_audio[g_audio_frames * 2] = left;
    g_audio[g_audio_frames * 2 + 1] = right;
    g_audio_frames += 1;
}

static size_t audio_sample_batch(const int16_t *data, size_t frames) {
    audio_reserve(frames);
    memcpy(g_audio + g_audio_frames * 2, data, frames * 2 * sizeof(int16_t));
    g_audio_frames += frames;
    return frames;
}

static void input_poll(void) {}

static int16_t input_state(unsigned port, unsigned device, unsigned index, unsigned id) {
    (void)index;
    if (device != RETRO_DEVICE_JOYPAD || port > 1) {
        return 0;
    }
    /* Genesis Plus GX reads the whole pad with RETRO_DEVICE_ID_JOYPAD_MASK. */
    if (id != RETRO_DEVICE_ID_JOYPAD_MASK && id > 15) {
        return 0;
    }
    uint16_t mask = g_pad[port];
    if (g_press_enabled && port == 0 && g_frame_index >= g_press_frame) {
        mask = (uint16_t)(mask | g_press_mask);
    }
    if (g_press2_enabled && port == 1 && g_frame_index >= g_press2_frame) {
        mask = (uint16_t)(mask | g_press2_mask);
    }
    if (id == RETRO_DEVICE_ID_JOYPAD_MASK) {
        return (int16_t)mask;
    }
    return (mask & (1u << id)) ? 1 : 0;
}

static void *load_sym(const char *name) {
    void *sym = dlsym(g_core, name);
    if (!sym) {
        die_fmt("missing symbol %s", name);
    }
    return sym;
}

static uint8_t *read_file(const char *path, size_t *size_out) {
    FILE *f = fopen(path, "rb");
    if (!f) {
        die_fmt("cannot open ROM %s: %s", path, strerror(errno));
    }
    if (fseek(f, 0, SEEK_END) != 0) {
        die("cannot seek ROM");
    }
    long n = ftell(f);
    if (n <= 0) {
        die("ROM is empty");
    }
    rewind(f);
    uint8_t *buf = (uint8_t *)malloc((size_t)n);
    if (!buf) {
        die("out of memory reading ROM");
    }
    if (fread(buf, 1, (size_t)n, f) != (size_t)n) {
        die("short read of ROM");
    }
    fclose(f);
    *size_out = (size_t)n;
    return buf;
}

static void write_rgb(const char *path) {
    if (!g_have_frame) {
        die("no framebuffer captured");
    }
    FILE *f = fopen(path, "wb");
    if (!f) {
        die_fmt("cannot write %s", path);
    }
    size_t n = (size_t)g_width * g_height * 3;
    if (fwrite(g_rgb, 1, n, f) != n) {
        die("short write of RGB framebuffer");
    }
    fclose(f);
}

static void write_u16le(FILE *f, uint16_t v) {
    uint8_t b[2] = {(uint8_t)(v & 0xFF), (uint8_t)(v >> 8)};
    fwrite(b, 1, 2, f);
}

static void write_u32le(FILE *f, uint32_t v) {
    uint8_t b[4] = {
        (uint8_t)(v & 0xFF),
        (uint8_t)((v >> 8) & 0xFF),
        (uint8_t)((v >> 16) & 0xFF),
        (uint8_t)((v >> 24) & 0xFF)};
    fwrite(b, 1, 4, f);
}

static void write_wav(const char *path) {
    FILE *f = fopen(path, "wb");
    if (!f) {
        die_fmt("cannot write %s", path);
    }
    uint32_t data_bytes = (uint32_t)(g_audio_frames * 4);
    fwrite("RIFF", 1, 4, f);
    write_u32le(f, 36 + data_bytes);
    fwrite("WAVE", 1, 4, f);
    fwrite("fmt ", 1, 4, f);
    write_u32le(f, 16);
    write_u16le(f, 1);
    write_u16le(f, 2);
    write_u32le(f, AUDIO_RATE);
    write_u32le(f, AUDIO_RATE * 4);
    write_u16le(f, 4);
    write_u16le(f, 16);
    fwrite("data", 1, 4, f);
    write_u32le(f, data_bytes);
    if (g_audio_frames > 0) {
        fwrite(g_audio, 4, g_audio_frames, f);
    }
    fclose(f);
}

static void mkdir_p(const char *path) {
    if (mkdir(path, 0755) != 0 && errno != EEXIST) {
        die_fmt("cannot create directory %s: %s", path, strerror(errno));
    }
}

static void usage(void) {
    fprintf(stderr,
            "usage: gpgx_oracle --core PATH --rom PATH --frames N --checkpoint N "
            "--region ntsc-u|ntsc-j|pal --rgb PATH --wav PATH --save-dir DIR --system-dir DIR "
            "[--press FRAME:MASK] [--press2 FRAME:MASK] [--pad 3|6]\n");
}

int main(int argc, char **argv) {
    const char *core_path = NULL;
    const char *rom_path = NULL;
    const char *rgb_path = NULL;
    const char *wav_path = NULL;
    const char *save_dir = NULL;
    const char *system_dir = NULL;
    unsigned frames = 0;
    unsigned checkpoint = 0;
    g_region = "ntsc-u";

    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--core") == 0 && i + 1 < argc) {
            core_path = argv[++i];
        } else if (strcmp(argv[i], "--rom") == 0 && i + 1 < argc) {
            rom_path = argv[++i];
        } else if (strcmp(argv[i], "--frames") == 0 && i + 1 < argc) {
            frames = (unsigned)strtoul(argv[++i], NULL, 10);
        } else if (strcmp(argv[i], "--checkpoint") == 0 && i + 1 < argc) {
            checkpoint = (unsigned)strtoul(argv[++i], NULL, 10);
        } else if (strcmp(argv[i], "--region") == 0 && i + 1 < argc) {
            g_region = argv[++i];
        } else if (strcmp(argv[i], "--rgb") == 0 && i + 1 < argc) {
            rgb_path = argv[++i];
        } else if (strcmp(argv[i], "--wav") == 0 && i + 1 < argc) {
            wav_path = argv[++i];
        } else if (strcmp(argv[i], "--save-dir") == 0 && i + 1 < argc) {
            save_dir = argv[++i];
        } else if (strcmp(argv[i], "--system-dir") == 0 && i + 1 < argc) {
            system_dir = argv[++i];
        } else if (strcmp(argv[i], "--press") == 0 && i + 1 < argc) {
            unsigned frame = 0;
            unsigned mask = 0;
            if (sscanf(argv[++i], "%u:%u", &frame, &mask) != 2) {
                die("invalid --press FRAME:MASK");
            }
            g_press_enabled = 1;
            g_press_frame = frame;
            g_press_mask = (uint16_t)mask;
        } else if (strcmp(argv[i], "--press2") == 0 && i + 1 < argc) {
            unsigned frame = 0;
            unsigned mask = 0;
            if (sscanf(argv[++i], "%u:%u", &frame, &mask) != 2) {
                die("invalid --press2 FRAME:MASK");
            }
            g_press2_enabled = 1;
            g_press2_frame = frame;
            g_press2_mask = (uint16_t)mask;
        } else if (strcmp(argv[i], "--pad") == 0 && i + 1 < argc) {
            g_pad_kind = atoi(argv[++i]);
            if (g_pad_kind != 3 && g_pad_kind != 6) {
                die("invalid --pad 3|6");
            }
        } else {
            usage();
            return 1;
        }
    }

    if (!core_path || !rom_path || !rgb_path || !wav_path || !save_dir || !system_dir || frames == 0 ||
        checkpoint == 0 || checkpoint > frames) {
        usage();
        return 1;
    }

    g_system_dir = system_dir;
    g_save_dir = save_dir;
    mkdir_p(system_dir);
    mkdir_p(save_dir);

    g_core = dlopen(core_path, RTLD_NOW);
    if (!g_core) {
        die_fmt("dlopen failed: %s", dlerror());
    }

    fn_set_environment set_environment = (fn_set_environment)load_sym("retro_set_environment");
    fn_void init = (fn_void)load_sym("retro_init");
    fn_set_video set_video = (fn_set_video)load_sym("retro_set_video_refresh");
    fn_set_audio set_audio = (fn_set_audio)load_sym("retro_set_audio_sample");
    fn_set_audio_batch set_audio_batch = (fn_set_audio_batch)load_sym("retro_set_audio_sample_batch");
    fn_set_input_poll set_input_poll = (fn_set_input_poll)load_sym("retro_set_input_poll");
    fn_set_input_state set_input_state = (fn_set_input_state)load_sym("retro_set_input_state");
    fn_get_system_info get_system_info = (fn_get_system_info)load_sym("retro_get_system_info");
    fn_load_game load_game = (fn_load_game)load_sym("retro_load_game");
    fn_void run = (fn_void)load_sym("retro_run");
    fn_get_system_av_info get_av = (fn_get_system_av_info)load_sym("retro_get_system_av_info");
    fn_void unload = (fn_void)load_sym("retro_unload_game");
    fn_void deinit = (fn_void)load_sym("retro_deinit");
    fn_set_controller set_controller = (fn_set_controller)load_sym("retro_set_controller_port_device");

    set_environment(environment_cb);
    init();
    set_video(video_refresh);
    set_audio(audio_sample);
    set_audio_batch(audio_sample_batch);
    set_input_poll(input_poll);
    set_input_state(input_state);

    struct retro_system_info sys;
    memset(&sys, 0, sizeof(sys));
    get_system_info(&sys);

    size_t rom_size = 0;
    uint8_t *rom = read_file(rom_path, &rom_size);
    struct retro_game_info game;
    memset(&game, 0, sizeof(game));
    game.path = rom_path;
    game.data = sys.need_fullpath ? NULL : rom;
    game.size = sys.need_fullpath ? 0 : rom_size;
    if (!load_game(&game)) {
        die("retro_load_game failed");
    }
    if (g_pad_kind == 3) {
        set_controller(0, RETRO_DEVICE_MDPAD_3B);
        set_controller(1, RETRO_DEVICE_MDPAD_3B);
    } else if (g_pad_kind == 6) {
        set_controller(0, RETRO_DEVICE_MDPAD_6B);
        set_controller(1, RETRO_DEVICE_MDPAD_6B);
    } else {
        set_controller(0, RETRO_DEVICE_JOYPAD);
        set_controller(1, RETRO_DEVICE_JOYPAD);
    }

    struct retro_system_av_info av;
    memset(&av, 0, sizeof(av));
    get_av(&av);
    if (av.timing.sample_rate < 44099.0 || av.timing.sample_rate > 44101.0) {
        die_fmt("unexpected sample rate %.2f (want 44100)", av.timing.sample_rate);
    }

    uint8_t checkpoint_rgb[MAX_WIDTH * MAX_HEIGHT * 3];
    unsigned checkpoint_w = 0;
    unsigned checkpoint_h = 0;
    int have_checkpoint = 0;

    for (unsigned frame = 1; frame <= frames; frame++) {
        g_frame_index = frame;
        run();
        if (frame == checkpoint) {
            if (!g_have_frame) {
                die("checkpoint frame produced no video");
            }
            checkpoint_w = g_width;
            checkpoint_h = g_height;
            memcpy(checkpoint_rgb, g_rgb, (size_t)g_width * g_height * 3);
            have_checkpoint = 1;
        }
    }

    if (!have_checkpoint) {
        die("checkpoint was not captured");
    }
    g_width = checkpoint_w;
    g_height = checkpoint_h;
    memcpy(g_rgb, checkpoint_rgb, (size_t)g_width * g_height * 3);
    g_have_frame = 1;

    write_rgb(rgb_path);
    write_wav(wav_path);
    printf("width=%u\nheight=%u\naudio_frames=%zu\n", g_width, g_height, g_audio_frames);

    unload();
    deinit();
    free(rom);
    free(g_audio);
    dlclose(g_core);
    return 0;
}
