#include "ai_display.h"

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static const uint8_t GLYPH_SPACE[7] = {
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
};

static const uint8_t GLYPH_A[7] = {
    0x0e, 0x11, 0x11, 0x1f, 0x11, 0x11, 0x11,
};

static const uint8_t GLYPH_I[7] = {
    0x1f, 0x04, 0x04, 0x04, 0x04, 0x04, 0x1f,
};

static const uint8_t GLYPH_K[7] = {
    0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11,
};

static const uint8_t GLYPH_O[7] = {
    0x0e, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0e,
};

static const uint8_t *glyph_for(char c) {
    switch (c) {
        case 'A':
        case 'a':
            return GLYPH_A;
        case 'I':
        case 'i':
            return GLYPH_I;
        case 'K':
        case 'k':
            return GLYPH_K;
        case 'O':
        case 'o':
            return GLYPH_O;
        case ' ':
        default:
            return GLYPH_SPACE;
    }
}

static void set_pixel_4bpp(uint8_t *fb, int x, int y, uint8_t value) {
    if (!fb || x < 0 || x >= AI_DISPLAY_WIDTH || y < 0 || y >= AI_DISPLAY_HEIGHT) {
        return;
    }

    int index = y * AI_DISPLAY_WIDTH + x;
    uint8_t *byte = &fb[index / 2];
    value &= 0x0f;

    if ((index & 1) == 0) {
        *byte = (uint8_t)((*byte & 0xf0) | value);
    } else {
        *byte = (uint8_t)((*byte & 0x0f) | (value << 4));
    }
}

static void fill_rect(uint8_t *fb, int x, int y, int w, int h, uint8_t value) {
    for (int yy = y; yy < y + h; yy++) {
        for (int xx = x; xx < x + w; xx++) {
            set_pixel_4bpp(fb, xx, yy, value);
        }
    }
}

static void draw_char(uint8_t *fb, int x, int y, char c, int scale, uint8_t value) {
    const uint8_t *glyph = glyph_for(c);

    for (int row = 0; row < 7; row++) {
        for (int col = 0; col < 5; col++) {
            if (glyph[row] & (1 << (4 - col))) {
                fill_rect(fb, x + col * scale, y + row * scale, scale, scale, value);
            }
        }
    }
}

static void draw_text(uint8_t *fb, int x, int y, const char *text, int scale, uint8_t value) {
    int cursor = x;
    for (const char *p = text; *p; p++) {
        draw_char(fb, cursor, y, *p, scale, value);
        cursor += 6 * scale;
    }
}

int main(int argc, char **argv) {
    const char *text = argc > 1 ? argv[1] : "AI OK";
    int scale = 10;
    int text_width = (int)strlen(text) * 6 * scale;
    int x = (AI_DISPLAY_WIDTH - text_width) / 2;
    int y = (AI_DISPLAY_HEIGHT - 7 * scale) / 2;

    ai_display_client_t *client = ai_display_init();
    if (!client) {
        fprintf(stderr, "ai_display_init failed\n");
        return 1;
    }

    int ret = ai_display_connect(client);
    if (ret != AI_DISPLAY_SUCCESS) {
        fprintf(stderr, "ai_display_connect failed: %s (%d)\n", ai_display_get_error_string(ret), ret);
        ai_display_cleanup(client);
        return 2;
    }

    ai_display_set_power_save_timeout(client, 0);
    ai_display_request_focus(client);

    uint8_t *fb = ai_display_get_framebuffer(client);
    if (!fb) {
        fprintf(stderr, "ai_display_get_framebuffer failed\n");
        ai_display_cleanup(client);
        return 3;
    }

    memset(fb, 0x00, AI_DISPLAY_FRAME_SIZE);
    draw_text(fb, x, y, text, scale, 0x0f);

    ret = ai_display_commit_frame(client, 0, 0, 0, AI_DISPLAY_WIDTH, AI_DISPLAY_HEIGHT);
    if (ret != AI_DISPLAY_SUCCESS) {
        fprintf(stderr, "ai_display_commit_frame failed: %s (%d)\n", ai_display_get_error_string(ret), ret);
        ai_display_cleanup(client);
        return 4;
    }

    printf("display_probe committed text: %s\n", text);
    sleep(8);
    ai_display_cleanup(client);
    return 0;
}
