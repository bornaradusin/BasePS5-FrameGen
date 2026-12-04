// SPDX-License-Identifier: GPL-3.0-or-later
/* Visual controls from the existing XML, independent of PS Patch System.
 * Invoked at launch while the existing patch transaction has stopped the game.
 * Full known fingerprint + per-site bytes + resolution context must match. */
#include "visual_patch_core.h"

struct vp_process { pid_t pid; uintptr_t base; };
static int vp_process_read(void *ctx, uint32_t rva, void *data, size_t len) {
    const struct vp_process *p = (const struct vp_process *)ctx;
    return rd(p->pid, p->base + rva, data, len);
}
static int vp_process_write(void *ctx, uint32_t rva, const void *data, size_t len) {
    const struct vp_process *p = (const struct vp_process *)ctx;
    return wr(p->pid, p->base + rva, data, len);
}
static int vp_fingerprint_ok(struct vp_process *p) {
    uint8_t buf[0x1000];
    uint64_t hash = UINT64_C(0xcbf29ce484222325);
    for (size_t r = 0; r < sizeof(FP_REGIONS) / sizeof(FP_REGIONS[0]); ++r) {
        const uint32_t n = FP_REGIONS[r].len;
        if (n > sizeof(buf) || vp_process_read(p, FP_REGIONS[r].va, buf, n) != 0) return 0;
        for (uint32_t i = 0; i < n; ++i) hash = (hash ^ buf[i]) * UINT64_C(0x100000001b3);
    }
    return hash == FP_HASH;
}
static void vp_report(const char *name, enum vp_result result) {
    static const char *const labels[] = {"already selected", "applied", "SKIPPED: unrecognised code",
        "SKIPPED: unreadable code", "FAILED: original bytes restored", "FAILED: rollback incomplete"};
    out("visuals: %s: %s\n", name, labels[result]);
}
static void one_patch_visuals(pid_t pid, uintptr_t base, const struct vs_config *cfg) {
    struct vp_process process = {pid, base};
    if (proc_stopped(pid) != 1 || !vp_fingerprint_ok(&process)) {
        out("visuals: SKIPPED: need a stopped game with the known 01.002.001 fingerprint\n");
        return;
    }
    uint8_t taa[21], pssr[11];
    vp_resolution_bytes(cfg->resolution, taa, pssr);
    const uint8_t *targets[3] = {taa, pssr, 0};
    if (vp_context_ok(&process, vp_process_read, &vp_resolution[0], vp_taa_context) &&
        vp_context_ok(&process, vp_process_read, &vp_resolution[1], vp_pssr_context)) {
        char name[64];
        if (cfg->resolution >= 101) snprintf(name, sizeof(name), "launch resolution %s", (const char *const[]){"QUALITY 1440P", "BALANCED 1260P", "FAST 1188P", "PERF 1116P"}[cfg->resolution - 101]);
        else if (cfg->resolution) snprintf(name, sizeof(name), "internal resolution %d%%", cfg->resolution);
        else snprintf(name, sizeof(name), "internal resolution STOCK");
        vp_report(name, vp_apply_group(&process, vp_process_read, vp_process_write, vp_resolution, targets, 2));
    } else out("visuals: internal resolution SKIPPED: surrounding instructions differ\n");
    if (vp_context_ok(&process, vp_process_read, vp_draw_distance, vp_lod_context)) {
        uint8_t lod[16]; vp_lod_bytes(cfg->lod_scale, lod); targets[0] = lod;
        char name[64];
        if (cfg->lod_scale) snprintf(name, sizeof(name), "draw distance %d%%", cfg->lod_scale);
        else snprintf(name, sizeof(name), "draw distance STOCK");
        vp_report(name, vp_apply_group(&process, vp_process_read, vp_process_write, vp_draw_distance, targets, 1));
    } else out("visuals: draw distance SKIPPED: surrounding instructions differ\n");
    /* Restore the other weather method first, then switch all three selected sites atomically.
     * A mismatch/failed rollback must never leave both methods enabled. */
    const struct vp_site *inactive = cfg->weather_fix == 1 ? vp_dynamic_weather : vp_weather;
    const struct vp_site *active = cfg->weather_fix == 1 ? vp_weather : vp_dynamic_weather;
    for (size_t i = 0; i < 3; ++i) targets[i] = inactive[i].orig;
    const enum vp_result restored = vp_apply_group(&process, vp_process_read, vp_process_write, inactive, targets, 3);
    vp_report("inactive weather method OFF", restored);
    if (restored == VP_UNCHANGED || restored == VP_APPLIED) {
        for (size_t i = 0; i < 3; ++i)
            targets[i] = cfg->weather_fix ? active[i].disabled : active[i].orig;
        vp_report(cfg->weather_fix == 1 ? "COMPACT weather ON" : cfg->weather_fix == 2 ? "DYNAMIC weather ON" : "weather OFF",
            vp_apply_group(&process, vp_process_read, vp_process_write, active, targets, 3));
    } else out("visuals: weather switch SKIPPED: inactive method could not be restored\n");
    const struct { const char *name; const struct vp_site *sites; size_t count; int enabled; } groups[] = {
        {"vignette", vp_vignette, sizeof(vp_vignette) / sizeof(vp_vignette[0]), cfg->vignette},
        {"depth of field", vp_dof, sizeof(vp_dof) / sizeof(vp_dof[0]), cfg->depth_of_field},
        {"lens flare", vp_flare, sizeof(vp_flare) / sizeof(vp_flare[0]), cfg->lens_flare},
    };
    for (size_t g = 0; g < sizeof(groups) / sizeof(groups[0]); ++g) {
        for (size_t i = 0; i < groups[g].count; ++i)
            targets[i] = groups[g].enabled ? groups[g].sites[i].orig : groups[g].sites[i].disabled;
        char name[64];
        snprintf(name, sizeof(name), "%s %s", groups[g].name, groups[g].enabled ? "ON" : "OFF");
        vp_report(name, vp_apply_group(&process, vp_process_read, vp_process_write,
                                      groups[g].sites, targets, groups[g].count));
    }
}
