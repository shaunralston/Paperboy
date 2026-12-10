#ifndef MAPLE_AUDIO_H
#define MAPLE_AUDIO_H

#include <gbdk/platform.h>
#include <stdint.h>

enum {
    MAPLE_FX_THROW,
    MAPLE_FX_DELIVER,
    MAPLE_FX_CRASH,
    MAPLE_FX_BUNDLE,
    MAPLE_FX_MISS,
    MAPLE_FX_FINISH,
    MAPLE_FX_DAMAGE,
    MAPLE_FX_OVER,
    MAPLE_FX_PORCH,
    MAPLE_FX_LAND,
    MAPLE_FX_COUNT
};

void maple_audio_begin(void) BANKED;
void maple_audio_tick(uint8_t pace) BANKED;
void maple_audio_fx(uint8_t kind) BANKED;
void maple_audio_stop(void) BANKED;

#endif
