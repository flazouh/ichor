// What the engine does not pass on from the Mac: a pinch on the trackpad, and the wish of the system
// for two clicks on a title bar, words for who listens to the screen, and the menus of the system.
#import <AppKit/AppKit.h>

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
