// What the engine does not pass on from the Mac: a pinch on the trackpad, and the wish of the system
// for two clicks on a title bar, words for who listens to the screen, and the menus of the system.
#import <AppKit/AppKit.h>
#import <AudioToolbox/AudioToolbox.h>
#import <QuartzCore/CAMetalLayer.h>
#import <objc/runtime.h>

// A window that was hidden may never give its pictures back, and to ask for another then holds up the
// whole app for a second. So it fails at once: the engine drops that frame, and draws again when the
// window shows. One that was never shown still has its first pictures, and needs them to appear.
@interface CAMetalLayer (Ichor)
@end
@implementation CAMetalLayer (Ichor)
+ (void)load {
    method_exchangeImplementations(class_getInstanceMethod(self, @selector(nextDrawable)), class_getInstanceMethod(self, @selector(ichor_nextDrawable)));
}
- (id<CAMetalDrawable>)ichor_nextDrawable {
    static const char spent;
    if (!NSThread.isMainThread) return [self ichor_nextDrawable];
    NSView *view = [(id)self.delegate isKindOfClass:NSView.class] ? (NSView *)self.delegate : nil;
    int n = [objc_getAssociatedObject(self, &spent) intValue];
    if (view.window.isVisible) n = 2;
    else if (view.window != nil && ++n > 2) return nil;
    objc_setAssociatedObject(self, &spent, @(n), OBJC_ASSOCIATION_RETAIN_NONATOMIC);
    return [self ichor_nextDrawable];
}
@end

static double pinched = 0.0;

float ichor_system_pinched(void) {
    static id watch = nil;
    if (watch == nil) {
        watch = [NSEvent addLocalMonitorForEventsMatchingMask:NSEventMaskMagnify handler:^NSEvent *(NSEvent *e) {
            pinched += e.magnification;
            return e;
        }];
    }
    float by = (float)pinched;
    pinched = 0.0;
    return by;
}

void ichor_system_widen(void) {
    NSWindow *window = NSApp.keyWindow ?: NSApp.mainWindow;
    if (window == nil) return;
    NSString *wish = [NSUserDefaults.standardUserDefaults stringForKey:@"AppleActionOnDoubleClick"];
    if ([wish isEqualToString:@"None"]) return;
    if ([wish isEqualToString:@"Minimize"]) [window performMiniaturize:nil];
    else [window performZoom:nil];
}

void ichor_system_say(const uint8_t *text, uint64_t len, uint64_t urgent) {
    NSString *words = text == NULL ? nil : [[NSString alloc] initWithBytes:text length:len encoding:NSUTF8StringEncoding];
    id window = NSApp.keyWindow ?: NSApp.mainWindow;
    if (words.length == 0 || window == nil) return;
    NSAccessibilityPostNotificationWithUserInfo(window, NSAccessibilityAnnouncementRequestedNotification, @{
        NSAccessibilityAnnouncementKey: words,
        NSAccessibilityPriorityKey: @(urgent ? NSAccessibilityPriorityHigh : NSAccessibilityPriorityMedium),
    });
}

// Menus come as lines, their fields between tabs: "M name", then "R label combo how group inside" for
// each row, where `how` has a d for one that is off and a c for one with a tick. A row is told by the
// number of its menu times ROWS and its own, plus 1. told_menus in components/menubar.blood writes them.
enum { ROWS = 1000 };
static uint64_t chosen = 0;

@interface IchorPicks : NSObject
- (void)pick:(NSMenuItem *)row;
@end
@implementation IchorPicks
// A menu that was there already asks this about each row.
- (BOOL)validateMenuItem:(NSMenuItem *)row { return [row.representedObject boolValue]; }
- (void)pick:(NSMenuItem *)row {
    chosen = (uint64_t)row.tag;
    // The run loop of the app sleeps until something happens.
    [NSApp postEvent:[NSEvent otherEventWithType:NSEventTypeApplicationDefined location:NSZeroPoint modifierFlags:0 timestamp:0 windowNumber:0 context:nil subtype:0 data1:0 data2:0] atStart:NO];
}
@end

static void set_keys(NSMenuItem *row, NSString *combo) {
    if (combo.length == 0) return;
    static NSDictionary *named = nil;
    if (named == nil) {
        #define KEY(c) [NSString stringWithFormat:@"%C", (unichar)(c)]
        named = @{ @"enter": @"\r", @"tab": @"\t", @"space": @" ", @"escape": KEY(27), @"backspace": KEY(8), @"delete": KEY(NSDeleteFunctionKey), @"up": KEY(NSUpArrowFunctionKey), @"down": KEY(NSDownArrowFunctionKey), @"left": KEY(NSLeftArrowFunctionKey), @"right": KEY(NSRightArrowFunctionKey) };
        #undef KEY
    }
    NSEventModifierFlags mask = 0;
    NSString *key = @"";
    for (NSString *part in [combo componentsSeparatedByString:@"+"]) {
        if ([part isEqualToString:@"mod"] || [part isEqualToString:@"cmd"]) mask |= NSEventModifierFlagCommand;
        else if ([part isEqualToString:@"shift"]) mask |= NSEventModifierFlagShift;
        else if ([part isEqualToString:@"alt"]) mask |= NSEventModifierFlagOption;
        else if ([part isEqualToString:@"ctrl"]) mask |= NSEventModifierFlagControl;
        else key = named[part] ?: part;
    }
    // Anything longer is a name that is not known here, and would be read as its first letter.
    if (key.length != 1) return;
    row.keyEquivalent = key;
    row.keyEquivalentModifierMask = mask;
}

// Adds the rows of one menu to `menu`, and tells `added` of each.
static void fill_menu(NSMenu *menu, NSArray<NSString *> *lines, NSInteger which, NSMutableArray<NSMenuItem *> *added) {
    static IchorPicks *picks = nil;
    if (picks == nil) picks = [[IchorPicks alloc] init];
    NSMutableDictionary<NSString *, NSMenuItem *> *seen = [NSMutableDictionary dictionary];
    NSString *group = @"";
    NSInteger i = 0;
    for (NSString *line in lines) {
        NSArray<NSString *> *f = [line componentsSeparatedByString:@"\t"];
        if (f.count < 6 || i >= ROWS) continue;
        NSMenuItem *row = [[NSMenuItem alloc] initWithTitle:f[1] action:@selector(pick:) keyEquivalent:@""];
        row.target = picks;
        row.tag = which * ROWS + i + 1;
        row.enabled = ![f[3] containsString:@"d"];
        row.representedObject = @(row.enabled);
        row.state = [f[3] containsString:@"c"] ? NSControlStateValueOn : NSControlStateValueOff;
        set_keys(row, f[2]);
        i++;
        NSMenuItem *over = f[5].length > 0 ? seen[f[5]] : nil;
        if (over != nil) {
            if (over.submenu == nil) { over.submenu = [[NSMenu alloc] initWithTitle:f[5]]; over.submenu.autoenablesItems = NO; over.action = nil; }
            [over.submenu addItem:row];
            continue;
        }
        if (![f[4] isEqualToString:group] && menu.numberOfItems > 0) {
            NSMenuItem *rule = [NSMenuItem separatorItem];
            [menu addItem:rule];
            [added addObject:rule];
        }
        group = f[4];
        seen[f[1]] = row;
        [menu addItem:row];
        [added addObject:row];
    }
}

static NSArray<NSArray<NSString *> *> *read_menus(const uint8_t *text, uint64_t len) {
    NSString *all = text == NULL ? nil : [[NSString alloc] initWithBytes:text length:len encoding:NSUTF8StringEncoding];
    NSMutableArray<NSMutableArray<NSString *> *> *out = [NSMutableArray array];
    for (NSString *line in [all componentsSeparatedByString:@"\n"]) {
        if ([line hasPrefix:@"M\t"]) [out addObject:[NSMutableArray arrayWithObject:[line substringFromIndex:2]]];
        else if ([line hasPrefix:@"R\t"]) [out.lastObject addObject:line];
    }
    return out;
}

void ichor_system_menus(const uint8_t *text, uint64_t len) {
    static NSMutableArray<NSMenuItem *> *added = nil;
    if (added == nil) added = [NSMutableArray array];
    for (NSMenuItem *row in added) [row.menu removeItem:row];
    [added removeAllObjects];
    NSMenu *bar = NSApp.mainMenu;
    if (bar == nil) return;
    NSInteger which = 0;
    for (NSArray<NSString *> *one in read_menus(text, len)) {
        NSArray<NSString *> *rows = [one subarrayWithRange:NSMakeRange(1, one.count - 1)];
        NSMenu *menu = nil;
        for (NSMenuItem *top in bar.itemArray) if ([top.submenu.title isEqualToString:one[0]]) menu = top.submenu;
        if (menu != nil) {
            // Its rows start a part of their own in a menu that is there already.
            NSMenuItem *rule = [NSMenuItem separatorItem];
            if (menu.numberOfItems > 0) { [menu addItem:rule]; [added addObject:rule]; }
            fill_menu(menu, rows, which, added);
        } else {
            NSMenuItem *top = [[NSMenuItem alloc] init];
            top.submenu = [[NSMenu alloc] initWithTitle:one[0]];
            top.submenu.autoenablesItems = NO;
            fill_menu(top.submenu, rows, which, [NSMutableArray array]);
            // Window stands last.
            [bar insertItem:top atIndex:MAX(bar.numberOfItems - 1, 0)];
            [added addObject:top];
        }
        which++;
    }
}

void ichor_system_open_menu(const uint8_t *text, uint64_t len) {
    NSArray<NSArray<NSString *> *> *all = read_menus(text, len);
    if (all.count == 0) return;
    NSMenu *menu = [[NSMenu alloc] initWithTitle:all[0][0]];
    menu.autoenablesItems = NO;
    fill_menu(menu, [all[0] subarrayWithRange:NSMakeRange(1, all[0].count - 1)], 0, [NSMutableArray array]);
    [menu popUpMenuPositioningItem:nil atLocation:NSEvent.mouseLocation inView:nil];
}

uint64_t ichor_system_chosen(void) {
    uint64_t was = chosen;
    chosen = 0;
    return was;
}

// The menu bar comes as "B state title words" and then its menu, told as the others are. The number of
// the menu is BAR_MENU in components/menubar.blood.
enum { BAR_MENU = 900 };
static NSStatusItem *bar_item = nil;

void ichor_system_bar(const uint8_t *text, uint64_t len) {
    NSString *all = text == NULL ? nil : [[NSString alloc] initWithBytes:text length:len encoding:NSUTF8StringEncoding];
    NSArray<NSString *> *f = [[all componentsSeparatedByString:@"\n"].firstObject componentsSeparatedByString:@"\t"];
    if (f.count < 4) {
        if (bar_item != nil) [NSStatusBar.systemStatusBar removeStatusItem:bar_item];
        bar_item = nil;
        return;
    }
    if (bar_item == nil) bar_item = [NSStatusBar.systemStatusBar statusItemWithLength:NSVariableStatusItemLength];
    // The system's own glyphs, which follow the bar over every wallpaper.
    NSDictionary *glyphs = @{ @"ready": @"mic.fill", @"listening": @"waveform", @"off": @"mic.slash.fill", @"stopped": @"exclamationmark.triangle.fill", @"recording": @"record.circle.fill" };
    NSImage *glyph = [NSImage imageWithSystemSymbolName:glyphs[f[1]] ?: f[1] accessibilityDescription:f[3]] ?: [NSImage imageWithSystemSymbolName:@"mic.fill" accessibilityDescription:f[3]];
    glyph.template = YES;
    bar_item.button.image = glyph;
    bar_item.button.contentTintColor = [f[1] isEqualToString:@"listening"] ? NSColor.systemBlueColor : [f[1] isEqualToString:@"recording"] ? NSColor.systemRedColor : nil;
    bar_item.button.imagePosition = NSImageLeading;
    bar_item.button.title = f[2].length > 0 ? [@" " stringByAppendingString:f[2]] : @"";
    bar_item.button.toolTip = f[3];
    NSArray<NSString *> *one = read_menus(text, len).firstObject;
    NSMenu *menu = [[NSMenu alloc] initWithTitle:one.firstObject ?: @""];
    menu.autoenablesItems = NO;
    if (one.count > 1) fill_menu(menu, [one subarrayWithRange:NSMakeRange(1, one.count - 1)], BAR_MENU, [NSMutableArray array]);
    bar_item.menu = menu;
}

// The window over other apps is the one panel of the engine that never hides.
static NSWindow *over_window(void) {
    for (NSWindow *w in NSApp.windows) if ([w isKindOfClass:NSPanel.class] && !w.canHide && (w.styleMask & NSWindowStyleMaskNonactivatingPanel)) return w;
    return nil;
}

static NSRect touch_rect;
static NSVisualEffectView *frost = nil;
static float frost_radius = -1.0f;
static id touch_watches[2];

static void let_through(void) {
    NSWindow *w = over_window();
    if (w == nil) return;
    BOOL through = !NSPointInRect([w convertPointFromScreen:NSEvent.mouseLocation], touch_rect);
    if (w.ignoresMouseEvents != through) w.ignoresMouseEvents = through;
}

void ichor_system_touches(float x, float y, float w, float h, float radius) {
    NSWindow *over = over_window();
    if (over == nil) return;
    BOOL on = w > 0.0f && h > 0.0f;
    if (!on) {
        touch_rect = NSZeroRect;
        frost.hidden = YES;
        for (int i = 0; i < 2; i++) { if (touch_watches[i] != nil) [NSEvent removeMonitor:touch_watches[i]]; touch_watches[i] = nil; }
        over.ignoresMouseEvents = YES;
        return;
    }
    NSRect now = NSMakeRect(x, over.contentView.bounds.size.height - y - h, w, h);
    touch_rect = now;
    if (touch_watches[0] == nil) {
        NSEventMask moves = NSEventMaskMouseMoved | NSEventMaskLeftMouseDragged;
        touch_watches[0] = [NSEvent addGlobalMonitorForEventsMatchingMask:moves handler:^(NSEvent *e) { (void)e; let_through(); }];
        touch_watches[1] = [NSEvent addLocalMonitorForEventsMatchingMask:moves handler:^NSEvent *(NSEvent *e) { let_through(); return e; }];
    }
    let_through();
    frost.hidden = radius <= 0.0f;
    if (radius <= 0.0f) return;
    if (frost == nil) {
        frost = [[NSVisualEffectView alloc] initWithFrame:now];
        frost.material = NSVisualEffectMaterialHUDWindow;
        frost.blendingMode = NSVisualEffectBlendingModeBehindWindow;
        frost.state = NSVisualEffectStateActive;
        [over.contentView addSubview:frost positioned:NSWindowBelow relativeTo:nil];
    }
    if (frost_radius != radius) {
        CGFloat r = radius, side = r * 2.0 + 1.0;
        NSImage *mask = [NSImage imageWithSize:NSMakeSize(side, side) flipped:NO drawingHandler:^BOOL(NSRect box) {
            [NSColor.blackColor set];
            [[NSBezierPath bezierPathWithRoundedRect:box xRadius:r yRadius:r] fill];
            return YES;
        }];
        mask.capInsets = NSEdgeInsetsMake(r, r, r, r);
        mask.resizingMode = NSImageResizingModeStretch;
        frost.maskImage = mask;
        frost_radius = radius;
    }
    if (!NSEqualRects(frost.frame, now)) frost.frame = now;
}

void ichor_system_sound(const uint8_t *text, uint64_t len, uint64_t after) {
    NSString *name = [[NSString alloc] initWithBytes:text length:len encoding:NSUTF8StringEncoding];
    if (!name.length) return;
    static NSMutableDictionary<NSString *, NSNumber *> *known;
    if (!known) known = [NSMutableDictionary dictionary];
    if (!known[name]) {
        NSURL *file = [NSBundle.mainBundle URLForResource:name withExtension:@"wav"];
        SystemSoundID made = 0;
        if (file) AudioServicesCreateSystemSoundID((__bridge CFURLRef)file, &made);
        known[name] = @(made);
    }
    SystemSoundID sound = known[name].unsignedIntValue;
    if (!sound) return;
    // Not on the main queue: a frame that takes long would hold up the next tick.
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(after * NSEC_PER_MSEC)), dispatch_get_global_queue(QOS_CLASS_USER_INTERACTIVE, 0), ^{ AudioServicesPlaySystemSound(sound); });
}

void ichor_system_step_back(void) { [NSApp hide:nil]; }

uint64_t ichor_system_is_sheer(void) { return NSWorkspace.sharedWorkspace.accessibilityDisplayShouldReduceTransparency ? 0 : 1; }

// The engine hears that the app was opened again and tells nobody. When the system asks it to quit it
// says no and closes the windows, which an app in the menu bar outlives: updates and a shutdown would
// wait for it. So both events are taken here: 1 for opened again, 2 for quit.
static uint64_t asked = 0;

@interface IchorAsked : NSObject
- (void)hear:(NSAppleEventDescriptor *)event with:(NSAppleEventDescriptor *)reply;
@end
@implementation IchorAsked
- (void)hear:(NSAppleEventDescriptor *)event with:(NSAppleEventDescriptor *)reply {
    (void)reply;
    if (event.eventID == kAEQuitApplication) asked = 2;
    else if (asked == 0) asked = 1;
    [NSApp postEvent:[NSEvent otherEventWithType:NSEventTypeApplicationDefined location:NSZeroPoint modifierFlags:0 timestamp:0 windowNumber:0 context:nil subtype:0 data1:0 data2:0] atStart:NO];
}
@end

uint64_t ichor_system_asked(void) {
    static IchorAsked *hears = nil;
    if (hears == nil) {
        hears = [[IchorAsked alloc] init];
        for (NSNumber *what in @[@(kAEReopenApplication), @(kAEQuitApplication)])
            [NSAppleEventManager.sharedAppleEventManager setEventHandler:hears andSelector:@selector(hear:with:) forEventClass:kCoreEventClass andEventID:what.unsignedIntValue];
    }
    uint64_t was = asked;
    asked = 0;
    return was;
}
