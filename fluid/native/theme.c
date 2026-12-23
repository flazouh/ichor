// What the engine does not say, asked of macOS itself: whether the system is set to dark, and whether
// any window of the app can be seen.
#include <stdint.h>

#ifdef __APPLE__
#include <CoreFoundation/CoreFoundation.h>
#include <objc/message.h>
#include <objc/runtime.h>

uint64_t fluid_system_is_dark(void) {
    // Without this a running process keeps the answer it had first.
    CFPreferencesSynchronize(kCFPreferencesAnyApplication, kCFPreferencesCurrentUser, kCFPreferencesAnyHost);
    // macOS keeps the key only while it is dark, also when it changes by itself with the day.
    CFPropertyListRef style = CFPreferencesCopyValue(CFSTR("AppleInterfaceStyle"), kCFPreferencesAnyApplication, kCFPreferencesCurrentUser, kCFPreferencesAnyHost);
    if (style == NULL) return 0;
    uint64_t dark = CFGetTypeID(style) == CFStringGetTypeID() && CFStringCompare((CFStringRef)style, CFSTR("Dark"), kCFCompareCaseInsensitive) == kCFCompareEqualTo;
    CFRelease(style);
    return dark;
}

// 0 while other windows cover all of the app's, or it is hidden, minimised or on another space.
uint64_t fluid_app_is_seen(void) {
    Class app_class = objc_getClass("NSApplication");
    if (app_class == NULL) return 1;
    id app = ((id (*)(Class, SEL))objc_msgSend)(app_class, sel_registerName("sharedApplication"));
    if (app == NULL) return 1;
    unsigned long state = ((unsigned long (*)(id, SEL))objc_msgSend)(app, sel_registerName("occlusionState"));
    return (state & (1UL << 1)) != 0;  // NSApplicationOcclusionStateVisible
}
#else
uint64_t fluid_system_is_dark(void) { return 0; }
uint64_t fluid_app_is_seen(void) { return 1; }
#endif
