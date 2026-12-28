#define _POSIX_C_SOURCE 200809L
#include <SDL3/SDL.h>
#include <SDL3/SDL_dialog.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum {
    BLOOD_EV_NONE = 0,
    BLOOD_EV_QUIT = 1,
    BLOOD_EV_KEY_DOWN = 2,
    BLOOD_EV_KEY_UP = 3,
    BLOOD_EV_DROP = 4,
    BLOOD_EV_RESIZE = 5,
    BLOOD_EV_PAD_DOWN = 6,
    BLOOD_EV_PAD_UP = 7,
    BLOOD_EV_DIALOG = 8,
    BLOOD_EV_FOCUS_LOST = 9
};

enum {
    BLOOD_SCALE_INTEGER = 0,
    BLOOD_SCALE_ASPECT = 1,
    BLOOD_SCALE_SQUARE = 2
};

static SDL_Window *g_window = NULL;
static SDL_Renderer *g_renderer = NULL;
static SDL_Texture *g_texture = NULL;
static SDL_AudioStream *g_audio = NULL;
static SDL_Gamepad *g_pads[2] = {NULL, NULL};
static int g_tex_w = 0;
static int g_tex_h = 0;
static int g_scale_mode = BLOOD_SCALE_INTEGER;
static int g_dar_43 = 1;
static int g_fullscreen = 0;
static uint8_t *g_present_rgb = NULL;
static int g_present_w = 0;
static int g_present_h = 0;
static uint8_t *g_window_rgb = NULL;
static int g_window_rgb_w = 0;
static int g_window_rgb_h = 0;
static int g_window_rgb_n = 0;
static char g_drop_path[4096];
static char g_dialog_path[4096];
static int g_dialog_ready = 0;
static int g_dialog_busy = 0;
static SDL_Mutex *g_dialog_mutex = NULL;
static int g_want_readback = 1;

static void dialog_lock(void) {
    if (g_dialog_mutex != NULL) {
        SDL_LockMutex(g_dialog_mutex);
    }
}

static void dialog_unlock(void) {
    if (g_dialog_mutex != NULL) {
        SDL_UnlockMutex(g_dialog_mutex);
    }
}
static int g_audio_limit = 44100 * 2 * 2 / 4; /* 250 ms of stereo s16 */
static char g_error[256];

static void set_error(const char *msg) {
    snprintf(g_error, sizeof(g_error), "%s", msg ? msg : "sdl error");
}

int32_t blood_sdl_copy_error(uint8_t *out, size_t cap) {
    size_t n = strlen(g_error);
    if (cap == 0) {
        return (int32_t)n;
    }
    if (n >= cap) {
        n = cap - 1;
    }
    memcpy(out, g_error, n);
    out[n] = 0;
    return (int32_t)n;
}

int32_t blood_sdl_compiled_version(void) {
    return (int32_t)SDL_VERSION;
}

int32_t blood_sdl_linked_version(void) {
    return (int32_t)SDL_GetVersion();
}

static void close_pads(void) {
    for (int i = 0; i < 2; i++) {
        if (g_pads[i] != NULL) {
            SDL_CloseGamepad(g_pads[i]);
            g_pads[i] = NULL;
        }
    }
}

static void open_pads(void) {
    close_pads();
    int count = 0;
    SDL_JoystickID *ids = SDL_GetGamepads(&count);
    if (ids == NULL) {
        return;
    }
    int slot = 0;
    for (int i = 0; i < count && slot < 2; i++) {
        SDL_Gamepad *pad = SDL_OpenGamepad(ids[i]);
        if (pad != NULL) {
            g_pads[slot++] = pad;
        }
    }
    SDL_free(ids);
}

void blood_sdl_set_readback(int32_t on) {
    g_want_readback = on != 0;
    if (!g_want_readback) {
        free(g_present_rgb);
        g_present_rgb = NULL;
        g_present_w = 0;
        g_present_h = 0;
        free(g_window_rgb);
        g_window_rgb = NULL;
        g_window_rgb_w = 0;
        g_window_rgb_h = 0;
        g_window_rgb_n = 0;
    }
}

int32_t blood_sdl_init(void) {
    g_error[0] = 0;
    SDL_SetAppMetadata("genesis.blood", "0.0.0", "com.genesis.blood");
    if (g_dialog_mutex == NULL) {
        g_dialog_mutex = SDL_CreateMutex();
    }
    if (!SDL_Init(SDL_INIT_VIDEO | SDL_INIT_AUDIO | SDL_INIT_GAMEPAD)) {
        set_error(SDL_GetError());
        return -1;
    }
    return 0;
}

void blood_sdl_quit(void) {
    close_pads();
    if (g_audio != NULL) {
        SDL_DestroyAudioStream(g_audio);
        g_audio = NULL;
    }
    if (g_texture != NULL) {
        SDL_DestroyTexture(g_texture);
        g_texture = NULL;
    }
    if (g_renderer != NULL) {
        SDL_DestroyRenderer(g_renderer);
        g_renderer = NULL;
    }
    if (g_window != NULL) {
        SDL_DestroyWindow(g_window);
        g_window = NULL;
    }
    free(g_present_rgb);
    g_present_rgb = NULL;
    free(g_window_rgb);
    g_window_rgb = NULL;
    g_window_rgb_n = 0;
    SDL_Quit();
}

static int ensure_texture(int w, int h) {
    if (g_texture != NULL && g_tex_w == w && g_tex_h == h) {
        return 0;
    }
    if (g_texture != NULL) {
        SDL_DestroyTexture(g_texture);
        g_texture = NULL;
    }
    g_texture = SDL_CreateTexture(g_renderer, SDL_PIXELFORMAT_RGB24, SDL_TEXTUREACCESS_STREAMING, w, h);
    if (g_texture == NULL) {
        set_error(SDL_GetError());
        return -1;
    }
    SDL_SetTextureScaleMode(g_texture, SDL_SCALEMODE_NEAREST);
    g_tex_w = w;
    g_tex_h = h;
    return 0;
}

int32_t blood_sdl_open(int32_t width, int32_t height, const uint8_t *title, size_t title_len) {
    char name[128];
    size_t n = title_len < sizeof(name) - 1 ? title_len : sizeof(name) - 1;
    memcpy(name, title, n);
    name[n] = 0;
    if (width < 160) {
        width = 640;
    }
    if (height < 120) {
        height = 480;
    }
    if (g_window != NULL) {
        if (g_texture != NULL) {
            SDL_DestroyTexture(g_texture);
            g_texture = NULL;
            g_tex_w = 0;
            g_tex_h = 0;
        }
        if (g_renderer != NULL) {
            SDL_DestroyRenderer(g_renderer);
            g_renderer = NULL;
        }
        SDL_DestroyWindow(g_window);
        g_window = NULL;
        g_fullscreen = 0;
    }
    if (g_audio != NULL) {
        SDL_DestroyAudioStream(g_audio);
        g_audio = NULL;
    }
    g_window = SDL_CreateWindow(name, width, height, SDL_WINDOW_RESIZABLE);
    if (g_window == NULL) {
        set_error(SDL_GetError());
        return -1;
    }
    g_renderer = SDL_CreateRenderer(g_window, "software");
    if (g_renderer == NULL) {
        g_renderer = SDL_CreateRenderer(g_window, NULL);
    }
    if (g_renderer == NULL) {
        set_error(SDL_GetError());
        SDL_DestroyWindow(g_window);
        g_window = NULL;
        return -1;
    }
    SDL_SetRenderDrawColor(g_renderer, 0, 0, 0, 255);
    SDL_AudioSpec spec;
    SDL_zero(spec);
    spec.format = SDL_AUDIO_S16;
    spec.channels = 2;
    spec.freq = 44100;
    g_audio = SDL_OpenAudioDeviceStream(SDL_AUDIO_DEVICE_DEFAULT_PLAYBACK, &spec, NULL, NULL);
    if (g_audio != NULL) {
        SDL_ResumeAudioStreamDevice(g_audio);
    }
    open_pads();
    return 0;
}

int32_t blood_sdl_set_fullscreen(int32_t on) {
    if (g_window == NULL) {
        return -1;
    }
    if (!SDL_SetWindowFullscreen(g_window, on != 0)) {
        set_error(SDL_GetError());
        return -1;
    }
    if (!SDL_SyncWindow(g_window)) {
        set_error(SDL_GetError());
        g_fullscreen = (SDL_GetWindowFlags(g_window) & SDL_WINDOW_FULLSCREEN) != 0;
        return -1;
    }
    g_fullscreen = on != 0;
    return 0;
}

int32_t blood_sdl_fullscreen(void) {
    return g_fullscreen;
}

int32_t blood_sdl_resize(int32_t width, int32_t height) {
    if (g_window == NULL) {
        return -1;
    }
    if (!SDL_SetWindowSize(g_window, width, height)) {
        set_error(SDL_GetError());
        return -1;
    }
    if (!SDL_SyncWindow(g_window)) {
        set_error(SDL_GetError());
        return -1;
    }
    return 0;
}

int32_t blood_sdl_window_w(void) {
    int w = 0;
    int h = 0;
    if (g_window != NULL) {
        SDL_GetWindowSize(g_window, &w, &h);
    }
    return w;
}

int32_t blood_sdl_window_h(void) {
    int w = 0;
    int h = 0;
    if (g_window != NULL) {
        SDL_GetWindowSize(g_window, &w, &h);
    }
    return h;
}

void blood_sdl_set_scale(int32_t mode, int32_t dar_43) {
    g_scale_mode = mode;
    g_dar_43 = dar_43 != 0;
}

static void dest_rect(int fb_w, int fb_h, SDL_FRect *dst) {
    int win_w = blood_sdl_window_w();
    int win_h = blood_sdl_window_h();
    if (win_w <= 0) {
        win_w = fb_w;
    }
    if (win_h <= 0) {
        win_h = fb_h;
    }
    float src_w = (float)fb_w;
    float src_h = (float)fb_h;
    if (g_dar_43 && g_scale_mode != BLOOD_SCALE_SQUARE) {
        src_w = (float)fb_h * 4.0f / 3.0f;
    }
    float scale_x = (float)win_w / src_w;
    float scale_y = (float)win_h / src_h;
    float scale = scale_x < scale_y ? scale_x : scale_y;
    if (g_scale_mode == BLOOD_SCALE_INTEGER) {
        int iscale = (int)scale;
        if (iscale < 1) {
            iscale = 1;
        }
        scale = (float)iscale;
        if (src_w * scale > (float)win_w || src_h * scale > (float)win_h) {
            scale = scale_x < scale_y ? scale_x : scale_y;
        }
    }
    dst->w = src_w * scale;
    dst->h = src_h * scale;
    dst->x = ((float)win_w - dst->w) * 0.5f;
    dst->y = ((float)win_h - dst->h) * 0.5f;
}

int32_t blood_sdl_present(const uint8_t *rgb, size_t nbytes, int32_t width, int32_t height) {
    if (g_renderer == NULL || rgb == NULL) {
        return -1;
    }
    if (nbytes < (size_t)width * (size_t)height * 3u) {
        set_error("framebuffer is truncated");
        return -1;
    }
    if (ensure_texture(width, height) != 0) {
        return -1;
    }
    if (!SDL_UpdateTexture(g_texture, NULL, rgb, width * 3)) {
        set_error(SDL_GetError());
        return -1;
    }
    SDL_FRect dst;
    dest_rect(width, height, &dst);
    SDL_SetRenderDrawColor(g_renderer, 0, 0, 0, 255);
    SDL_RenderClear(g_renderer);
    SDL_RenderTexture(g_renderer, g_texture, NULL, &dst);
    if (g_want_readback) {
        SDL_Surface *surf = SDL_RenderReadPixels(g_renderer, NULL);
        if (surf == NULL) {
            set_error(SDL_GetError());
            return -1;
        }
        SDL_Surface *converted = SDL_ConvertSurface(surf, SDL_PIXELFORMAT_RGB24);
        SDL_DestroySurface(surf);
        if (converted == NULL) {
            set_error(SDL_GetError());
            return -1;
        }
        int win_bytes = converted->w * converted->h * 3;
        if (g_window_rgb == NULL || g_window_rgb_w != converted->w || g_window_rgb_h != converted->h) {
            free(g_window_rgb);
            g_window_rgb = (uint8_t *)malloc((size_t)win_bytes);
            g_window_rgb_w = converted->w;
            g_window_rgb_h = converted->h;
        }
        if (g_window_rgb == NULL) {
            SDL_DestroySurface(converted);
            set_error("window readback allocation failed");
            return -1;
        }
        for (int y = 0; y < converted->h; y++) {
            memcpy(g_window_rgb + y * converted->w * 3,
                   (uint8_t *)converted->pixels + y * converted->pitch,
                   (size_t)converted->w * 3u);
        }
        g_window_rgb_n = win_bytes;

        size_t need = (size_t)width * (size_t)height * 3u;
        if (g_present_rgb == NULL || g_present_w != width || g_present_h != height) {
            free(g_present_rgb);
            g_present_rgb = (uint8_t *)malloc(need);
            g_present_w = width;
            g_present_h = height;
        }
        if (g_present_rgb == NULL) {
            SDL_DestroySurface(converted);
            set_error("present readback allocation failed");
            return -1;
        }
        if (dst.w <= 0.0f || dst.h <= 0.0f) {
            SDL_DestroySurface(converted);
            set_error("present destination rectangle is empty");
            return -1;
        }
        for (int y = 0; y < height; y++) {
            int sy = (int)(dst.y + ((float)y + 0.5f) * dst.h / (float)height);
            if (sy < 0) {
                sy = 0;
            }
            if (sy >= converted->h) {
                sy = converted->h - 1;
            }
            for (int x = 0; x < width; x++) {
                int sx = (int)(dst.x + ((float)x + 0.5f) * dst.w / (float)width);
                if (sx < 0) {
                    sx = 0;
                }
                if (sx >= converted->w) {
                    sx = converted->w - 1;
                }
                size_t src = ((size_t)sy * (size_t)converted->w + (size_t)sx) * 3u;
                size_t out = ((size_t)y * (size_t)width + (size_t)x) * 3u;
                g_present_rgb[out] = g_window_rgb[src];
                g_present_rgb[out + 1] = g_window_rgb[src + 1];
                g_present_rgb[out + 2] = g_window_rgb[src + 2];
            }
        }
        SDL_DestroySurface(converted);
    }
    SDL_RenderPresent(g_renderer);
    return 0;
}

int32_t blood_sdl_copy_present(uint8_t *out, size_t cap) {
    if (g_present_rgb == NULL) {
        return 0;
    }
    size_t need = (size_t)g_present_w * (size_t)g_present_h * 3u;
    if (cap < need) {
        return -1;
    }
    memcpy(out, g_present_rgb, need);
    return (int32_t)need;
}

int32_t blood_sdl_present_w(void) {
    return g_present_w;
}

int32_t blood_sdl_present_h(void) {
    return g_present_h;
}

int32_t blood_sdl_copy_window(uint8_t *out, size_t cap) {
    if (g_window_rgb == NULL || g_window_rgb_n <= 0) {
        return 0;
    }
    if (cap < (size_t)g_window_rgb_n) {
        return -1;
    }
    memcpy(out, g_window_rgb, (size_t)g_window_rgb_n);
    return g_window_rgb_n;
}

int32_t blood_sdl_window_rgb_w(void) {
    return g_window_rgb_w;
}

int32_t blood_sdl_window_rgb_h(void) {
    return g_window_rgb_h;
}

int32_t blood_sdl_audio_queue(const uint8_t *pcm, size_t nbytes) {
    if (g_audio == NULL || pcm == NULL || nbytes == 0) {
        return 0;
    }
    int queued = SDL_GetAudioStreamQueued(g_audio);
    if (queued < 0) {
        queued = 0;
    }
    if (queued >= g_audio_limit) {
        return queued;
    }
    size_t room = (size_t)(g_audio_limit - queued);
    if (nbytes > room) {
        nbytes = room;
    }
    if (!SDL_PutAudioStreamData(g_audio, pcm, (int)nbytes)) {
        set_error(SDL_GetError());
        return -1;
    }
    return SDL_GetAudioStreamQueued(g_audio);
}

int32_t blood_sdl_audio_queued(void) {
    if (g_audio == NULL) {
        return 0;
    }
    int queued = SDL_GetAudioStreamQueued(g_audio);
    return queued < 0 ? 0 : queued;
}

int32_t blood_sdl_audio_limit(void) {
    return g_audio_limit;
}

void blood_sdl_audio_set_limit(int32_t bytes) {
    if (bytes < 1024) {
        bytes = 1024;
    }
    g_audio_limit = bytes;
}

static int32_t map_pad_button(Uint8 button) {
    switch (button) {
    case SDL_GAMEPAD_BUTTON_SOUTH:
        return 0x0010; /* B */
    case SDL_GAMEPAD_BUTTON_EAST:
        return 0x0020; /* C */
    case SDL_GAMEPAD_BUTTON_WEST:
        return 0x0040; /* A */
    case SDL_GAMEPAD_BUTTON_NORTH:
        return 0x0100; /* Z */
    case SDL_GAMEPAD_BUTTON_LEFT_SHOULDER:
        return 0x0200; /* Y */
    case SDL_GAMEPAD_BUTTON_RIGHT_SHOULDER:
        return 0x0400; /* X */
    case SDL_GAMEPAD_BUTTON_BACK:
        return 0x0800; /* Mode */
    case SDL_GAMEPAD_BUTTON_START:
        return 0x0080;
    case SDL_GAMEPAD_BUTTON_DPAD_UP:
        return 0x0001;
    case SDL_GAMEPAD_BUTTON_DPAD_DOWN:
        return 0x0002;
    case SDL_GAMEPAD_BUTTON_DPAD_LEFT:
        return 0x0004;
    case SDL_GAMEPAD_BUTTON_DPAD_RIGHT:
        return 0x0008;
    default:
        return 0;
    }
}

int32_t blood_sdl_poll(void) {
    SDL_Event ev;
    while (SDL_PollEvent(&ev)) {
        switch (ev.type) {
        case SDL_EVENT_QUIT:
        case SDL_EVENT_WINDOW_CLOSE_REQUESTED:
            return BLOOD_EV_QUIT;
        case SDL_EVENT_KEY_DOWN:
            if (ev.key.repeat) {
                continue;
            }
            return (BLOOD_EV_KEY_DOWN) | ((int32_t)ev.key.scancode << 8);
        case SDL_EVENT_KEY_UP:
            return (BLOOD_EV_KEY_UP) | ((int32_t)ev.key.scancode << 8);
        case SDL_EVENT_DROP_FILE:
            if (ev.drop.data != NULL) {
                snprintf(g_drop_path, sizeof(g_drop_path), "%s", ev.drop.data);
            } else {
                g_drop_path[0] = 0;
            }
            return BLOOD_EV_DROP;
        case SDL_EVENT_WINDOW_RESIZED:
        case SDL_EVENT_WINDOW_PIXEL_SIZE_CHANGED:
            return BLOOD_EV_RESIZE;
        case SDL_EVENT_WINDOW_FOCUS_LOST:
            return BLOOD_EV_FOCUS_LOST;
        case SDL_EVENT_WINDOW_ENTER_FULLSCREEN:
            g_fullscreen = 1;
            continue;
        case SDL_EVENT_WINDOW_LEAVE_FULLSCREEN:
            g_fullscreen = 0;
            continue;
        case SDL_EVENT_GAMEPAD_ADDED:
        case SDL_EVENT_GAMEPAD_REMOVED:
            open_pads();
            continue;
        case SDL_EVENT_GAMEPAD_BUTTON_DOWN:
        case SDL_EVENT_GAMEPAD_BUTTON_UP: {
            int32_t mask = map_pad_button(ev.gbutton.button);
            if (mask == 0) {
                continue;
            }
            int32_t which = 0;
            if (g_pads[1] != NULL && SDL_GetGamepadID(g_pads[1]) == ev.gbutton.which) {
                which = 1;
            }
            int32_t kind = ev.type == SDL_EVENT_GAMEPAD_BUTTON_DOWN ? BLOOD_EV_PAD_DOWN : BLOOD_EV_PAD_UP;
            return kind | (mask << 8) | (which << 24);
        }
        default:
            break;
        }
    }
    dialog_lock();
    int ready = g_dialog_ready;
    if (ready) {
        g_dialog_ready = 0;
    }
    dialog_unlock();
    if (ready) {
        return BLOOD_EV_DIALOG;
    }
    return BLOOD_EV_NONE;
}

int32_t blood_sdl_copy_drop(uint8_t *out, size_t cap) {
    size_t n = strlen(g_drop_path);
    if (cap == 0) {
        return (int32_t)n;
    }
    if (n >= cap) {
        n = cap - 1;
    }
    memcpy(out, g_drop_path, n);
    out[n] = 0;
    return (int32_t)n;
}

int32_t blood_sdl_copy_dialog(uint8_t *out, size_t cap) {
    dialog_lock();
    size_t n = strlen(g_dialog_path);
    if (cap == 0) {
        dialog_unlock();
        return (int32_t)n;
    }
    if (n >= cap) {
        n = cap - 1;
    }
    memcpy(out, g_dialog_path, n);
    out[n] = 0;
    dialog_unlock();
    return (int32_t)n;
}

static void SDLCALL dialog_cb(void *userdata, const char *const *filelist, int filter) {
    (void)userdata;
    (void)filter;
    dialog_lock();
    g_dialog_path[0] = 0;
    if (filelist != NULL && filelist[0] != NULL) {
        snprintf(g_dialog_path, sizeof(g_dialog_path), "%s", filelist[0]);
    }
    g_dialog_ready = 1;
    g_dialog_busy = 0;
    dialog_unlock();
}

int32_t blood_sdl_open_dialog(void) {
    static const SDL_DialogFileFilter filters[] = {
        {"Mega Drive ROMs", "md;bin;gen;zip"},
        {"All files", "*"},
    };
    dialog_lock();
    if (g_dialog_busy) {
        dialog_unlock();
        return -1;
    }
    g_dialog_busy = 1;
    g_dialog_ready = 0;
    g_dialog_path[0] = 0;
    dialog_unlock();
    SDL_ShowOpenFileDialog(dialog_cb, NULL, g_window, filters, 2, NULL, false);
    return 0;
}

int32_t blood_sdl_gamepad_mask(int32_t port) {
    if (port < 0 || port > 1 || g_pads[port] == NULL) {
        return 0;
    }
    SDL_Gamepad *pad = g_pads[port];
    int32_t mask = 0;
    if (SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_SOUTH)) {
        mask |= 1 << 0;
    }
    if (SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_EAST)) {
        mask |= 1 << 1;
    }
    if (SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_WEST)) {
        mask |= 1 << 2;
    }
    if (SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_NORTH)) {
        mask |= 1 << 3;
    }
    if (SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_LEFT_SHOULDER)) {
        mask |= 1 << 4;
    }
    if (SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_RIGHT_SHOULDER)) {
        mask |= 1 << 5;
    }
    if (SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_BACK)) {
        mask |= 1 << 6;
    }
    if (SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_START)) {
        mask |= 1 << 7;
    }
    if (SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_DPAD_UP)) {
        mask |= 1 << 8;
    }
    if (SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_DPAD_DOWN)) {
        mask |= 1 << 9;
    }
    if (SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_DPAD_LEFT)) {
        mask |= 1 << 10;
    }
    if (SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_DPAD_RIGHT)) {
        mask |= 1 << 11;
    }
    Sint16 ax = SDL_GetGamepadAxis(pad, SDL_GAMEPAD_AXIS_LEFTX);
    Sint16 ay = SDL_GetGamepadAxis(pad, SDL_GAMEPAD_AXIS_LEFTY);
    if (ax < -16000) {
        mask |= 1 << 10;
    }
    if (ax > 16000) {
        mask |= 1 << 11;
    }
    if (ay < -16000) {
        mask |= 1 << 8;
    }
    if (ay > 16000) {
        mask |= 1 << 9;
    }
    return mask;
}
