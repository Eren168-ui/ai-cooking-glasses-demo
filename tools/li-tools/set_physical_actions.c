#include "ai_audio.h"

#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    int disabled = 0;
    if (argc > 1) {
        disabled = atoi(argv[1]) ? 1 : 0;
    }

    ai_audio_t *client = ai_audio_init(NULL);
    if (!client) {
        printf("init failed\n");
        return 1;
    }

    int rc = ai_audio_set_disable_aicore_physical_actions(client, disabled);
    if (rc != AI_AUDIO_SUCCESS) {
        printf("set failed: %s (%d)\n", ai_audio_get_error_string(rc), rc);
        ai_audio_cleanup(client);
        return 1;
    }

    int current = -1;
    rc = ai_audio_get_disable_aicore_physical_actions(client, &current);
    if (rc != AI_AUDIO_SUCCESS) {
        printf("query failed: %s (%d)\n", ai_audio_get_error_string(rc), rc);
        ai_audio_cleanup(client);
        return 1;
    }

    printf("disable_aicore_physical_actions=%s\n", current ? "ENABLED" : "DISABLED");
    ai_audio_cleanup(client);
    return current == disabled ? 0 : 1;
}
