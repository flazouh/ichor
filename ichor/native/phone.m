// A page of Ichor in a UIKit app. It started as BloodViewController.m of Blood's own UI package, and differs in this:
// the page is drawn for a finger, it follows light and dark, a keyboard types into it key by key, a hidden field gets
// the system's secure keyboard, and there is a clipboard. It scrolls in a scroll view of the system, and the bars around
// it, the way back, the questions and what the hand feels are the system's own too. What they show comes from the page.
#import "phone.h"
#import "ui_abi.h"
#import <AudioToolbox/AudioToolbox.h>
#import <CoreHaptics/CoreHaptics.h>
#import <QuartzCore/CAMetalLayer.h>
#import <UniformTypeIdentifiers/UniformTypeIdentifiers.h>

// HostEvent on the wire: points in sixteenths, time in monotonic ns.
enum { Tick = 1, Resize, Move, Down, Up, Scroll, Key, Did = 200, Reach = 201, Stands = 202 };
enum { WantsFrame = 1, WantsKeyboard = 2, WantsSecret = 4, ScrollsInside = 8, HasNews = 16, Turns = 32 };
// What someone did with a bar, or answered.
enum { DidTab = 0, DidBack, DidAct, DidYes, DidNo };
// How many points of the screen one point of the page takes: [[TOUCH_SCALE]] in Ichor.
static const CGFloat Scale = 1.4;

@class IchorStage;

@interface IchorSurface : UIView <UIKeyInput, UIEditMenuInteractionDelegate>
@property(nonatomic) UIEditMenuInteraction *menu;
@property(nonatomic) uint64_t handle;
@property(nonatomic, weak) IchorViewController *owner;
@property(nonatomic) UiMetal *renderer;
@property(nonatomic) CADisplayLink *link;
@property(nonatomic) BOOL secret, typing;
@property(nonatomic) NSDictionary<NSNumber *, UIAccessibilityElement *> *elements;
@property(nonatomic, weak) UITouch *finger;
@property(nonatomic) CGPoint origin, previous;
@property(nonatomic) BOOL dragging, suspended, retry, inFlight;
@property(nonatomic) CGSize size;
@property(nonatomic) CGFloat scale;
// What the bars at the top and the foot take of the page, in its own points.
@property(nonatomic) UIEdgeInsets bars;
@property(nonatomic, weak) IchorStage *stage;
// The finger is on something that scrolls by itself. A choice changed under the finger that was just lifted.
@property(nonatomic) BOOL inner, lifted, chose;
// The next frame comes in the same moment as what the system moves. The page that is due is about to be drawn.
@property(nonatomic) BOOL inStep, standing;
@property(nonatomic, readonly) BOOL held;
- (void)hold;
- (void)shows;
- (BOOL)send:(uint32_t)kind mods:(uint32_t)mods a:(int32_t)a b:(int32_t)b text:(NSData *)text;
- (void)look;
- (void)stand;
@end

// The scroll view of one page. The page that is drawn is as large as the view and stays in its place: how far this is
// scrolled goes to it, and it draws itself there. Past an end it moves as a whole. While another page is drawn this one
// keeps its place and a picture of how it was left.
@interface IchorStage : UIScrollView <UIScrollViewDelegate>
@property(nonatomic, weak) IchorSurface *surface;
@property(nonatomic) UIView *picture;
// The name of a place in its bar. It comes in when the large one on the page is scrolled away.
@property(nonatomic, weak) UILabel *name;
// The bar at the top when nothing is scrolled, which is the highest it gets.
@property(nonatomic) CGFloat top;
// It moves by itself, and not by a finger. It is drawn again, and not yet where it was.
@property(nonatomic) BOOL placing, returns;
- (void)follow;
- (CGFloat)gone;
@end

// One page under the bars.
@interface IchorLeaf : UIViewController
@property(nonatomic, copy) NSString *key;
@property(nonatomic) IchorStage *stage;
// What stands at the end of its bar.
@property(nonatomic, copy) NSString *dress;
@end

@interface IchorViewController () <UITabBarControllerDelegate, UINavigationControllerDelegate>
- (void)news:(NSDictionary *)news;
- (void)willTouch;
- (void)turn;
- (void)chose;
@end

@interface IchorElement : UIAccessibilityElement
@property(nonatomic) uint64_t node;
@end

static UIAccessibilityTraits a11yTraitsForNode(const UiA11yNode *node) {
    UIAccessibilityTraits traits = UIAccessibilityTraitStaticText;
    if (node->role == UI_A11Y_ROLE_BUTTON || node->role == UI_A11Y_ROLE_SWITCH) {
        traits = UIAccessibilityTraitButton;
        if (node->role == UI_A11Y_ROLE_SWITCH) {
            if (@available(iOS 17.0, *)) {
                traits |= UIAccessibilityTraitToggleButton;
            }
        }
    }
    if (node->role == UI_A11Y_ROLE_TEXT_FIELD) traits = UIAccessibilityTraitNone;
    if (node->flags & UI_A11Y_FLAG_DISABLED) traits |= UIAccessibilityTraitNotEnabled;
    if (node->flags & (UI_A11Y_FLAG_SELECTED | UI_A11Y_FLAG_CHECKED)) traits |= UIAccessibilityTraitSelected;
    return traits;
}

@implementation IchorElement
- (BOOL)accessibilityActivate {
    if (!(self.accessibilityTraits & UIAccessibilityTraitButton) ||
        (self.accessibilityTraits & UIAccessibilityTraitNotEnabled)) return NO;
    IchorSurface *surface = self.accessibilityContainer;
    if (surface.elements[@(_node)] != self) return NO;
    return [surface send:UI_EV_A11Y_ACTION mods:UI_A11Y_ACT_PRESS a:(int32_t)_node b:(int32_t)(_node >> 32) text:nil];
}
@end

// Active synchronous borrows keyed by Blood handle (main thread only).
// Never interpret a Blood integer as a native pointer.
static NSMapTable<NSNumber *, IchorSurface *> *activeSurfaces(void) {
    static NSMapTable<NSNumber *, IchorSurface *> *table;
    static dispatch_once_t once;
    dispatch_once(&once, ^{
        table = [NSMapTable strongToWeakObjectsMapTable];
    });
    return table;
}

static IchorSurface *surface(uint64_t h) {
    if (!h || !NSThread.isMainThread) return nil;
    IchorSurface *s = [activeSurfaces() objectForKey:@(h)];
    return s && s.inFlight && s.handle == h ? s : nil;
}

float blood_ui_measure_text(uint64_t h, const uint8_t *p, uint64_t n, float pt, uint64_t weight,
                            const uint8_t *family, uint64_t len) {
    return ui_metal_measure_text(surface(h).renderer, p, n, pt, (uint32_t)weight, family, len);
}

uint64_t blood_ui_font_metrics(uint64_t h, float size_pt, uint64_t face, float *out, uint64_t out_cap) {
    IchorSurface *s = surface(h);
    if (!s || !s.renderer || !out || out_cap < 4u || face > UINT32_MAX) return 0;
    float m[4] = { 0 };
    if (!ui_metal_font_metrics(s.renderer, size_pt, (uint32_t)face, m)) return 0;
    memcpy(out, m, sizeof m);
    return 4;
}

uint64_t blood_ui_toggle_fullscreen(uint64_t h) { (void)h; return 0; }

// What is copied stays on this phone and is gone after a minute.
uint64_t blood_ui_clipboard_write(uint64_t h, const uint8_t *p, uint64_t n) {
    if (!surface(h) || (n && !p)) return 0;
    NSString *text = [[NSString alloc] initWithBytes:p length:n encoding:NSUTF8StringEncoding];
    if (!text) return 0;
    [UIPasteboard.generalPasteboard setItems:@[@{UTTypeUTF8PlainText.identifier: text}] options:@{
        UIPasteboardOptionLocalOnly: @YES, UIPasteboardOptionExpirationDate: [NSDate dateWithTimeIntervalSinceNow:60]}];
    return 1;
}
uint64_t blood_ui_clipboard_read(uint64_t h, uint8_t *out, uint64_t room) {
    NSData *text = surface(h) ? [UIPasteboard.generalPasteboard.string dataUsingEncoding:NSUTF8StringEncoding] : nil;
    if (text.length && out && room >= text.length) memcpy(out, text.bytes, text.length);
    return text.length;
}

uint64_t blood_ui_image(uint64_t h, uint64_t image, const uint8_t *rgba, uint64_t len, uint64_t w, uint64_t high) {
    IchorSurface *s = surface(h);
    if (!s || image > UINT32_MAX || w > UINT32_MAX || high > UINT32_MAX) return 0;
    return ui_metal_upload_image(s.renderer, (uint32_t)image, rgba, len, (uint32_t)w, (uint32_t)high);
}
uint64_t blood_ui_image_release(uint64_t h, uint64_t image) {
    IchorSurface *s = surface(h);
    if (!s || !image || image > UINT32_MAX) return 0;
    ui_metal_release_image(s.renderer, (uint32_t)image);
    return 1;
}

uint64_t blood_ui_present_frame(uint64_t h, const QuadInst *q, uint64_t nq, const TriInst *tri, uint64_t nt,
    const IconRun *icons, uint64_t ni, const TextRun *runs, uint64_t nr, const uint8_t *bytes, uint64_t nb,
    const StrokeInst *lines, uint64_t nl, const ImageInst *images, uint64_t nm, const ClipRect *clips, uint64_t nc,
    uint64_t flags, uint64_t sidebar) {
    IchorSurface *s = surface(h);
    // Accept known PresentArgs.flags bits: active (0x1), frame kind (0x6), offscreen (0x8), sync tx (0x10).
    const uint64_t known_flags = 1uLL | 6uLL | (uint64_t)UI_PRESENT_OFFSCREEN | (uint64_t)UI_PRESENT_SYNC_TX;
    if (!s || (flags & ~known_flags) != 0uLL || sidebar || (nq | nt | ni | nr | nl | nc) > UINT32_MAX) return 0;
    bool offscreen = (flags & UI_PRESENT_OFFSCREEN) != 0uLL;
    bool sync_tx = ((flags & UI_PRESENT_SYNC_TX) != 0uLL || s.inStep || s.held) && [NSThread isMainThread];
    if (s.inStep) [s hold];
    s.inStep = NO;
    // Extend a solid root behind the safe area, using the same linear sRGB as Metal.
    if (!offscreen && nq && q[0].fill[3] == 1 && q[0].rect[2] + 1 > s.size.width && q[0].rect[3] + 1 > s.size.height) {
        CGColorSpaceRef space = CGColorSpaceCreateWithName(kCGColorSpaceLinearSRGB);
        CGFloat rgba[] = {q[0].fill[0], q[0].fill[1], q[0].fill[2], 1};
        // What dims the whole page dims the strip under it too.
        for (uint64_t i = 1; i < nq; i++) {
            const blood_f16x4 f = q[i].fill;
            const blood_f32x4 r = q[i].rect;
            if (f[3] <= 0 || f[3] >= 1 || f[0] + f[1] + f[2] > 0 || r[0] > 0 || r[2] + 1 < s.size.width || r[1] + r[3] + 1 < s.size.height || r[1] > s.size.height / 4) continue;
            for (int c = 0; c < 3; c++) rgba[c] *= 1 - f[3];
        }
        CGColorRef color = CGColorCreate(space, rgba);
        s.stage.backgroundColor = [UIColor colorWithCGColor:color];
        CGColorRelease(color);
        CGColorSpaceRelease(space);
    }
    uint64_t dropped = ui_metal_dropped_frames(s.renderer);
    uint64_t us = ui_metal_render_frame(s.renderer, q, (uint32_t)nq, tri, (uint32_t)nt, icons, (uint32_t)ni,
        runs, (uint32_t)nr, bytes, nb, lines, (uint32_t)nl, images, (uint32_t)nm, clips, (uint32_t)nc,
        0, (sync_tx ? UI_METAL_FRAME_SYNC | UI_METAL_FRAME_NO_GLYPH_BUDGET : 0u) | (offscreen ? UI_METAL_FRAME_OFFSCREEN : 0u));
    if (sync_tx) ui_metal_trace_sync_tx(s.renderer, 8u, false, 0uLL);
    s.retry = ui_metal_dropped_frames(s.renderer) != dropped;
    return us;
}

static NSString *span(const uint8_t *p, uint64_t n, uint32_t start, uint32_t size) {
    if (!size || start > n || size > n - start) return nil;
    return [[NSString alloc] initWithBytes:p + start length:size encoding:NSUTF8StringEncoding];
}

uint64_t blood_ui_a11y_update(uint64_t h, const UiA11yNode *nodes, uint64_t count,
    const uint64_t *removed, uint64_t removedCount, const uint8_t *p, uint64_t n, uint64_t focus, uint64_t focusChanged) {
    (void)removed; (void)focus; (void)focusChanged;
    IchorSurface *s = surface(h);
    // ui.ios.Surface.frame submits the full clipped visible() snapshot, so removed IDs are already absent from nodes.
    if (!s || count > UINT32_MAX || (count && !nodes) || (removedCount && !removed) || (n && !p)) return 0;
    NSArray *prevOrdered = s.accessibilityElements;
    BOOL layoutChanged = (prevOrdered == nil && count > 0) || (prevOrdered.count != count);
    NSMutableArray *ordered = [NSMutableArray arrayWithCapacity:(NSUInteger)count];
    NSMutableDictionary *next = [NSMutableDictionary dictionaryWithCapacity:(NSUInteger)count];
    for (uint64_t i = 0; i < count; i++) {
        const UiA11yNode *node = &nodes[i];
        NSNumber *key = @(node->id);
        IchorElement *existing = (IchorElement *)s.elements[key];
        IchorElement *e = existing ?: [[IchorElement alloc] initWithAccessibilityContainer:s];
        CGRect frame = CGRectMake(node->x * Scale, node->y * Scale, node->w * Scale, node->h * Scale);
        if (!layoutChanged && (!existing || prevOrdered[(NSUInteger)i] != e ||
            !CGRectEqualToRect(e.accessibilityFrameInContainerSpace, frame))) {
            layoutChanged = YES;
        }
        e.node = node->id;
        e.accessibilityLabel = span(p, n, node->label_at, node->label_len);
        e.accessibilityValue = span(p, n, node->value_at, node->value_len);
        UIAccessibilityTraits traits = a11yTraitsForNode(node);
        if (existing && s.lifted && (existing.accessibilityTraits ^ traits) & UIAccessibilityTraitSelected) s.chose = YES;
        e.accessibilityTraits = traits;
        e.accessibilityHint = node->role == UI_A11Y_ROLE_TEXT_FIELD ? @"Text field. Double tap to write." : nil;
        e.accessibilityFrameInContainerSpace = frame;
        next[key] = e;
        [ordered addObject:e];
    }
    s.elements = next;
    s.accessibilityElements = ordered;
    if (layoutChanged) {
        UIAccessibilityPostNotification(UIAccessibilityLayoutChangedNotification, nil);
    }
    return 1;
}

uint64_t blood_ui_a11y_announce(uint64_t h, const uint8_t *p, uint64_t n, uint64_t polite) {
    IchorSurface *s = surface(h);
    if (!s || !p || !n || n > UINT32_MAX) return 0;
    NSString *msg = span(p, n, 0, (uint32_t)n);
    if (!msg.length) return 0;
    NSAttributedString *attr = [[NSAttributedString alloc]
        initWithString:msg
            attributes:@{UIAccessibilitySpeechAttributeQueueAnnouncement: @(polite != 0)}];
    UIAccessibilityPostNotification(UIAccessibilityAnnouncementNotification, attr);
    return 1;
}

static int32_t fixed(CGFloat x) { return (int32_t)lrint(x * 16); }

@implementation IchorSurface { BOOL _holds; double _until; }
+ (Class)layerClass { return CAMetalLayer.class; }
- (BOOL)canBecomeFirstResponder { return YES; }

- (instancetype)initWithFrame:(CGRect)frame {
    if (!(self = [super initWithFrame:frame])) return nil;
    [self addGestureRecognizer:[[UIHoverGestureRecognizer alloc] initWithTarget:self action:@selector(hover:)]];
    _menu = [[UIEditMenuInteraction alloc] initWithDelegate:self];
    [self addInteraction:_menu];
    UILongPressGestureRecognizer *rest = [[UILongPressGestureRecognizer alloc] initWithTarget:self action:@selector(rested:)];
    rest.cancelsTouchesInView = NO;
    [self addGestureRecognizer:rest];
    NSNotificationCenter *nc = NSNotificationCenter.defaultCenter;
    [nc addObserver:self selector:@selector(suspend:) name:UIApplicationWillResignActiveNotification object:nil];
    [nc addObserver:self selector:@selector(resume:) name:UIApplicationDidBecomeActiveNotification object:nil];
    [self registerForTraitChanges:@[UITraitUserInterfaceStyle.class] withAction:@selector(turned)];
    return self;
}
- (void)turned { _link.paused = NO; }

// A finger that rests on the field in use brings the system's own menu. What is pasted that way needs no question.
- (void)rested:(UILongPressGestureRecognizer *)recognizer {
    if (recognizer.state != UIGestureRecognizerStateBegan || !_typing || _dragging) return;
    CGPoint at = [recognizer locationInView:self];
    dispatch_async(dispatch_get_main_queue(), ^{
        if (!self.isFirstResponder) [self becomeFirstResponder];
        [self.menu presentEditMenuWithConfiguration:[UIEditMenuConfiguration configurationWithIdentifier:nil sourcePoint:at]];
    });
}
- (BOOL)canPerformAction:(SEL)action withSender:(id)sender {
    (void)sender;
    return action == @selector(paste:) && _typing && UIPasteboard.generalPasteboard.hasStrings;
}
- (void)paste:(id)sender {
    (void)sender;
    NSString *text = UIPasteboard.generalPasteboard.string;
    if (text.length && _typing) [self send:UI_EV_COMMIT mods:0 a:0 b:0 text:[text dataUsingEncoding:NSUTF8StringEncoding]];
}

- (void)didMoveToWindow {
    [super didMoveToWindow];
    [_link invalidate];
    _link = nil;
    // Between two pages it has no window for a moment.
    if (!self.window) { _finger = nil; return; }
    _inStep = YES;
    _link = [CADisplayLink displayLinkWithTarget:self selector:@selector(tick:)];
    // As often as the display can. Over 60 an iPhone also asks for CADisableMinimumFrameDurationOnPhone in Info.plist.
    _link.preferredFrameRateRange = CAFrameRateRangeMake(80, 120, 120);
    _link.paused = YES;
    [_link addToRunLoop:NSRunLoop.mainRunLoop forMode:NSRunLoopCommonModes];
    [self resume:nil];
}

- (void)dealloc {
    if (_handle) ichor_phone_close(_handle);
    if (_renderer) ui_metal_destroy(_renderer);
}

- (void)suspend:(NSNotification *)notification {
    (void)notification;
    _finger = nil;
    _suspended = YES;
    _link.paused = YES;
}

- (void)resume:(NSNotification *)notification {
    (void)notification;
    _suspended = NO;
    _size = CGSizeZero;
    [self setNeedsLayout];
}

- (void)layoutSubviews {
    [super layoutSubviews];
    CGSize size = CGSizeMake(self.bounds.size.width / Scale, self.bounds.size.height / Scale);
    CGFloat scale = self.window.screen.scale * Scale;
    // The page runs under the bars, and hears how high they are.
    UIEdgeInsets bars = UIEdgeInsetsMake(_stage.top / Scale, 0, _stage.adjustedContentInset.bottom / Scale, 0);
    if (_suspended || !self.window || size.width < 1 || size.height < 1 || scale <= 0) return;
    if (_handle && _renderer && CGSizeEqualToSize(_size, size) && _scale == scale && UIEdgeInsetsEqualToEdgeInsets(_bars, bars)) return;
    if (!_handle) {
        _handle = ichor_phone_open();
        if (!_handle) { NSLog(@"Cannot open the page: %s", blood_last_trap_msg()); return; }
        [_owner opened];
    }
    if (!_renderer) {
        _renderer = ui_metal_create((__bridge void *)self.layer, size.width, size.height, scale, false);
        if (!_renderer) { NSLog(@"Cannot initialize Metal"); return; }
    } else {
        ui_metal_resize(_renderer, size.width, size.height, scale);
    }
    // The page stays where it is while the keyboard slides, and is never stretched to the heights between.
    self.contentMode = UIViewContentModeTopLeft;
    self.layer.contentsScale = scale / Scale;
    _size = size;
    _scale = scale;
    _bars = bars;
    [self send:Resize mods:[self barsOnWire] a:fixed(size.width) b:fixed(size.height) text:nil];
}

- (uint32_t)barsOnWire { return (uint32_t)fixed(_bars.top) | (uint32_t)fixed(_bars.bottom) << 16; }

/// A frame now, for a page that sleeps: it learns the time.
- (void)look {
    if (![self send:_retry ? Resize : Tick mods:_retry ? [self barsOnWire] : 0 a:fixed(_size.width) b:fixed(_size.height) text:nil] && !_suspended) _link.paused = NO;
}

/// The page that is due, now that the system has turned to it.
- (void)stand {
    _standing = YES;
    [_stage layoutIfNeeded];
    [self setNeedsLayout];
    [self layoutIfNeeded];
    _standing = NO;
    _inStep = YES;
    [self send:Stands mods:0 a:fixed(_size.width) b:fixed(_size.height) text:nil];
    [_stage follow];
}

// A frame that goes with what the system does now is in sight once the system has done it and the display has shown it.
// One that goes its own way before that takes its place away, and then neither of them shows.
- (BOOL)held { return _holds || CACurrentMediaTime() < _until; }
- (void)hold {
    if (_holds) return;
    _holds = YES;
    __weak IchorSurface *me = self;
    // After the one of Core Animation, which has the order 2000000.
    CFRunLoopObserverRef done = CFRunLoopObserverCreateWithHandler(NULL, kCFRunLoopBeforeWaiting | kCFRunLoopExit, false, 2000001, ^(CFRunLoopObserverRef it, CFRunLoopActivity at) { (void)it; (void)at; [me shows]; });
    CFRunLoopAddObserver(CFRunLoopGetMain(), done, kCFRunLoopCommonModes);
    CFRelease(done);
}

// Two frames of a display with 60 of them, from when the system has done it.
- (void)shows { _holds = NO; _until = CACurrentMediaTime() + 0.034; }

- (void)tick:(CADisplayLink *)link {
    (void)link;
    if (self.held) return;
    [self send:_retry ? Resize : Tick mods:_retry ? [self barsOnWire] : 0 a:fixed(_size.width) b:fixed(_size.height) text:nil];
}

- (BOOL)send:(uint32_t)kind mods:(uint32_t)mods a:(int32_t)a b:(int32_t)b text:(NSData *)text {
    if (_suspended || !_renderer || !_handle || _inFlight || !NSThread.isMainThread) return NO;
    uint64_t handle = _handle;
    NSNumber *key = @(handle);
    NSMapTable<NSNumber *, IchorSurface *> *active = activeSurfaces();
    if ([active objectForKey:key]) return NO;
    _inFlight = YES;
    [active setObject:self forKey:key];
    uint32_t requests = ichor_phone_event(handle, kind, mods, a, b, (uint64_t)(CACurrentMediaTime() * 1e9),
        self.traitCollection.userInterfaceStyle == UIUserInterfaceStyleDark, UIAccessibilityIsReduceMotionEnabled(), text.bytes, text.length);
    if ([active objectForKey:key] == self) [active removeObjectForKey:key];
    _inFlight = NO;
    if (blood_last_trap_code()) { NSLog(@"Blood frame failed: %s", blood_last_trap_msg()); _link.paused = YES; return NO; }
    _link.paused = !_retry && !(requests & WantsFrame);
    BOOL secret = (requests & WantsSecret) != 0;
    if (secret != _secret) { _secret = secret; if (self.isFirstResponder) [self reloadInputViews]; }
    if (!(requests & WantsKeyboard) != !self.isFirstResponder) dispatch_async(dispatch_get_main_queue(), ^{ [self keyboard]; });
    _typing = (requests & WantsKeyboard) != 0;
    if (kind == Down) _inner = (requests & ScrollsInside) != 0;
    if (!(requests & Turns) && kind != Reach) [_stage follow];
    if (requests & HasNews) [self hear];
    if ((requests & Turns) && !_standing) [_owner turn];
    return YES;
}
- (void)hear {
    NSMutableData *said = [NSMutableData dataWithLength:16384];
    uint64_t n = ichor_phone_says(_handle, said.mutableBytes, said.length);
    if (n > said.length) {
        said.length = n;
        n = ichor_phone_says(_handle, said.mutableBytes, said.length);
    }
    said.length = n;
    NSDictionary *news = n ? [NSJSONSerialization JSONObjectWithData:said options:0 error:nil] : nil;
    if ([news isKindOfClass:NSDictionary.class]) [_owner news:news];
}

- (void)point:(uint32_t)kind at:(CGPoint)p {
    [self send:kind mods:0 a:fixed(p.x / Scale) b:fixed(p.y / Scale) text:nil];
}
- (void)hover:(UIHoverGestureRecognizer *)recognizer {
    if (!_finger) [self point:Move at:recognizer.state == UIGestureRecognizerStateEnded ? CGPointMake(-1, -1) : [recognizer locationInView:self]];
}
- (void)touchesBegan:(NSSet<UITouch *> *)touches withEvent:(UIEvent *)event {
    (void)event;
    _finger = touches.anyObject;
    _origin = _previous = [_finger locationInView:self];
    _dragging = NO;
    [_owner willTouch];
    [self point:Down at:_origin];
}
// The stage scrolls the page. What scrolls inside of it follows the finger here.
- (void)track:(UITouch *)touch {
    if (!_inner) return;
    CGPoint p = [touch locationInView:self];
    if (!_dragging && hypot(p.x - _origin.x, p.y - _origin.y) > 7) {
        _dragging = YES;
        [self point:UI_EV_BLUR at:_origin];
    }
    if (_dragging) {
        // EV_SCROLL uses content-motion sign (+b moves content down, matching AppKit scrollingDeltaY).
        [self send:Scroll mods:0 a:0 b:fixed((p.y - _previous.y) / Scale) text:nil];
        _previous = p;
    }
}
- (void)touchesMoved:(NSSet<UITouch *> *)touches withEvent:(UIEvent *)event {
    (void)event;
    if (_finger && [touches containsObject:_finger]) [self track:_finger];
}
- (void)touchesEnded:(NSSet<UITouch *> *)touches withEvent:(UIEvent *)event {
    (void)event;
    if (!_finger || ![touches containsObject:_finger]) return;
    [self track:_finger];
    if (!_dragging) {
        _lifted = YES;
        _chose = NO;
        [self point:Up at:[_finger locationInView:self]];
        _lifted = NO;
        if (_chose) [_owner chose];
    }
    _finger = nil;
    [self keyboard];
}
- (void)touchesCancelled:(NSSet<UITouch *> *)touches withEvent:(UIEvent *)event {
    (void)touches; (void)event;
    _finger = nil;
    [self point:UI_EV_BLUR at:_origin];
    [self keyboard];
}
// The keyboard follows the field in use. Asked for outside of a frame, because it moves the page.
// Never under a finger: what it is on would move away before it is lifted.
- (void)keyboard {
    if (_finger) return;
    if (_typing && !self.isFirstResponder) [self becomeFirstResponder];
    else if (!_typing && self.isFirstResponder) [self resignFirstResponder];
}
- (BOOL)hasText { return YES; }
- (void)insertText:(NSString *)text {
    // With no field in use a key would press the button that has the focus.
    if (!_typing) return;
    if ([text isEqualToString:@"\n"]) { [self send:Key mods:0 a:UI_KEY_ENTER b:0 text:nil]; return; }
    [self send:UI_EV_COMMIT mods:0 a:0 b:0 text:[text dataUsingEncoding:NSUTF8StringEncoding]];
}
- (void)deleteBackward { [self send:Key mods:0 a:UI_KEY_BACKSPACE b:0 text:nil]; }
- (BOOL)isSecureTextEntry { return _secret; }
- (UITextAutocorrectionType)autocorrectionType { return UITextAutocorrectionTypeNo; }
- (UITextAutocapitalizationType)autocapitalizationType { return UITextAutocapitalizationTypeNone; }
- (UITextSpellCheckingType)spellCheckingType { return UITextSpellCheckingTypeNo; }
- (UITextSmartQuotesType)smartQuotesType { return UITextSmartQuotesTypeNo; }
- (UITextSmartDashesType)smartDashesType { return UITextSmartDashesTypeNo; }
- (UITextInlinePredictionType)inlinePredictionType { return UITextInlinePredictionTypeNo; }
- (void)pressesBegan:(NSSet<UIPress *> *)presses withEvent:(UIPressesEvent *)event {
    UIKey *key = presses.anyObject.key;
    if (key && (key.keyCode == UIKeyboardHIDUsageKeyboardEscape || key.keyCode == UIKeyboardHIDUsageKeyboardTab ||
                key.keyCode == UIKeyboardHIDUsageKeyboardReturnOrEnter)) {
        int code = key.keyCode == UIKeyboardHIDUsageKeyboardEscape ? UI_KEY_ESCAPE :
            key.keyCode == UIKeyboardHIDUsageKeyboardTab ? UI_KEY_TAB : UI_KEY_ENTER;
        [self send:Key mods:key.modifierFlags & UIKeyModifierShift ? 2 : 0 a:code b:0 text:nil];
    } else [super pressesBegan:presses withEvent:event];
}
@end

@implementation IchorStage
- (instancetype)initWithFrame:(CGRect)frame {
    if (!(self = [super initWithFrame:frame])) return nil;
    self.delegate = self;
    self.alwaysBounceVertical = YES;
    self.showsHorizontalScrollIndicator = NO;
    self.delaysContentTouches = NO;
    self.contentInsetAdjustmentBehavior = UIScrollViewContentInsetAdjustmentAlways;
    self.translatesAutoresizingMaskIntoConstraints = NO;
    return self;
}
// What the page is at now: 0 at its start, with the bar at its highest.
- (CGFloat)gone { return self.contentOffset.y + _top; }
- (CGFloat)most { return MAX(self.contentSize.height + self.adjustedContentInset.bottom - self.bounds.size.height, -_top); }

- (void)setPicture:(UIView *)picture {
    [_picture removeFromSuperview];
    _picture = picture;
    if (!picture) return;
    picture.userInteractionEnabled = NO;
    picture.accessibilityElementsHidden = YES;
    [self addSubview:picture];
}
- (void)place {
    CGFloat y = self.contentOffset.y;
    CGRect to = (CGRect){{0, MIN(MAX(y, -_top), self.most)}, self.bounds.size};
    if (!CGRectEqualToRect(_surface.frame, to)) _surface.frame = to;
    _name.alpha = MIN(MAX((self.gone - 60) / 20, 0), 1);
}
- (void)layoutSubviews {
    [super layoutSubviews];
    CGFloat bar = self.adjustedContentInset.top;
    // While someone scrolls the bar gets lower, which is no news for the page.
    if (!self.isTracking && !self.isDecelerating && bar > _top) {
        BOOL rests = fabs(self.gone) < 1;
        _top = bar;
        _placing = YES;
        if (rests) self.contentOffset = CGPointMake(0, -_top);
        _placing = NO;
        [_surface setNeedsLayout];
    }
    [self place];
}
- (void)adjustedContentInsetDidChange {
    [super adjustedContentInsetDidChange];
    [self setNeedsLayout];
    [_surface setNeedsLayout];
}
// The page was drawn. It may be longer now, or have moved to show the field in use.
- (void)follow {
    if (_returns || !_surface.handle || self.bounds.size.height < 1) return;
    uint64_t reach = ichor_phone_reach(_surface.handle);
    CGFloat most = (reach >> 32) / 16.0 * Scale, at = (reach & UINT32_MAX) / 16.0 * Scale;
    CGSize size = CGSizeMake(self.bounds.size.width, MAX(most + self.bounds.size.height - _top - self.adjustedContentInset.bottom, 1));
    _placing = YES;
    if (fabs(size.height - self.contentSize.height) > 0.2 || size.width != self.contentSize.width) self.contentSize = size;
    BOOL past = self.gone < 0 || self.contentOffset.y > self.most;
    if (!self.isTracking && !self.isDecelerating && !past && fabs(at - self.gone) > 0.6) self.contentOffset = CGPointMake(0, at - _top);
    _placing = NO;
    [self place];
}
- (void)scrollViewDidScroll:(UIScrollView *)view {
    (void)view;
    [self place];
    if (_placing || !_surface) return;
    CGFloat to = MIN(MAX(self.gone, 0), self.most + _top);
    [_surface send:Reach mods:0 a:0 b:fixed(to / Scale) text:nil];
}
- (BOOL)gestureRecognizerShouldBegin:(UIGestureRecognizer *)recognizer {
    if (recognizer == self.panGestureRecognizer && _surface.inner) return NO;
    return [super gestureRecognizerShouldBegin:recognizer];
}
@end

@implementation IchorLeaf
- (void)viewDidLoad {
    [super viewDidLoad];
    UIView *on = self.view;
    _stage = [[IchorStage alloc] initWithFrame:on.bounds];
    [on addSubview:_stage];
    // It ends where the keyboard starts, and at the foot of the screen without one.
    on.keyboardLayoutGuide.usesBottomSafeArea = NO;
    [NSLayoutConstraint activateConstraints:@[
        [_stage.topAnchor constraintEqualToAnchor:on.topAnchor],
        [_stage.leadingAnchor constraintEqualToAnchor:on.leadingAnchor],
        [_stage.trailingAnchor constraintEqualToAnchor:on.trailingAnchor],
        [_stage.bottomAnchor constraintEqualToAnchor:on.keyboardLayoutGuide.topAnchor]
    ]];
    [self setContentScrollView:_stage forEdge:NSDirectionalRectEdgeTop | NSDirectionalRectEdgeBottom];
}
@end

static UIColor *ground(NSDictionary *bars) {
    NSArray<NSNumber *> *c = bars[@"ground"];
    if (c.count < 3) return UIColor.systemBackgroundColor;
    CGColorSpaceRef space = CGColorSpaceCreateWithName(kCGColorSpaceLinearSRGB);
    CGFloat rgba[] = {c[0].doubleValue, c[1].doubleValue, c[2].doubleValue, 1};
    CGColorRef made = CGColorCreate(space, rgba);
    UIColor *color = [UIColor colorWithCGColor:made];
    CGColorRelease(made);
    CGColorSpaceRelease(space);
    return color;
}

@implementation IchorViewController {
    // The one page that is drawn, on the stage of the leaf in sight.
    IchorSurface *_surface;
    // Where the page is with no bars.
    IchorLeaf *_bare;
    UITabBarController *_tabs;
    NSDictionary *_bars;
    // How the page looked before the system took it away for another place.
    UIView *_before;
    UIAlertController *_question;
    NSString *_asked;
    // The bars change soon. They change now. Another page is due. More than one step back is being told.
    BOOL _late, _arranging, _turns, _telling, _waits;
    CHHapticEngine *_hand;
    UISelectionFeedbackGenerator *_pick;
    UINotificationFeedbackGenerator *_tell;
}
- (void)viewDidLoad {
    [super viewDidLoad];
    _surface = [[IchorSurface alloc] initWithFrame:CGRectZero];
    _surface.owner = self;
    _bare = [IchorLeaf new];
    [self hold:_bare];
    [self draw:_bare];
    _pick = [UISelectionFeedbackGenerator new];
    _tell = [UINotificationFeedbackGenerator new];
}
- (uint64_t)page { return _surface.handle; }
- (void)look { [_surface look]; }
- (void)opened {}

// The pages.

- (void)hold:(UIViewController *)child {
    [self addChildViewController:child];
    child.view.frame = self.view.bounds;
    child.view.autoresizingMask = UIViewAutoresizingFlexibleWidth | UIViewAutoresizingFlexibleHeight;
    [self.view addSubview:child.view];
    [child didMoveToParentViewController:self];
}
- (void)drop:(UIViewController *)child {
    [child willMoveToParentViewController:nil];
    [child.view removeFromSuperview];
    [child removeFromParentViewController];
}
- (IchorLeaf *)leaf:(NSString *)key root:(BOOL)root {
    IchorLeaf *leaf = [IchorLeaf new];
    leaf.key = key;
    leaf.view.backgroundColor = ground(_bars);
    leaf.navigationItem.backButtonDisplayMode = UINavigationItemBackButtonDisplayModeMinimal;
    return leaf;
}
- (void)draw:(IchorLeaf *)leaf {
    [leaf loadViewIfNeeded];
    if (_surface.stage == leaf.stage) return;
    _surface.stage.surface = nil;
    _surface.stage = leaf.stage;
    leaf.stage.surface = _surface;
    [leaf.stage insertSubview:_surface atIndex:0];
    [leaf.stage setNeedsLayout];
    [_surface setNeedsLayout];
}
- (IchorLeaf *)drawn {
    for (UINavigationController *nav in _tabs.viewControllers)
        for (IchorLeaf *leaf in nav.viewControllers)
            if (_surface.stage && _surface.stage == leaf.stage) return leaf;
    return _bare;
}
- (void)willTouch { if (!_hand) [self wake]; [_pick prepare]; }
// Another page is due, and nothing of it is drawn yet.
- (void)turn {
    _turns = YES;
    if (!_telling) [self arrange];
}
- (void)leave:(IchorLeaf *)leaf {
    if (!_before) _before = [_surface snapshotViewAfterScreenUpdates:NO];
    _before.frame = _surface.frame;
    leaf.stage.picture = _before;
    _before = nil;
}

- (void)news:(NSDictionary *)news {
    if ([news[@"new"] boolValue]) {
        id bars = news[@"bars"];
        _bars = [bars isKindOfClass:NSDictionary.class] ? bars : nil;
        [self arrangeSoon];
    }
    for (NSDictionary *feel in news[@"feels"]) [self feel:feel];
}
// Never inside of a frame of the page.
- (void)arrangeSoon {
    if (_late) return;
    _late = YES;
    dispatch_async(dispatch_get_main_queue(), ^{
        self->_late = NO;
        [self arrange];
    });
}
- (void)arrange {
    [self ask:_bars[@"asks"]];
    if (![_bars[@"tabs"] count]) {
        if (_tabs) {
            [self fade];
            [self draw:_bare];
            [self drop:_tabs];
            _tabs = nil;
        }
        [self stood];
        return;
    }
    NSArray<NSDictionary *> *tabs = _bars[@"tabs"];
    NSArray<NSString *> *trail = _bars[@"trail"];
    if (!trail.count) { [self stood]; return; }
    if (_tabs.viewControllers.count != tabs.count) {
        [self fade];
        if (_tabs) { [self draw:_bare]; [self drop:_tabs]; }
        _tabs = [UITabBarController new];
        _tabs.delegate = self;
        _tabs.view.tintColor = [UIColor colorWithRed:0 green:0x6d / 255.0 blue:0xf0 / 255.0 alpha:1];
        NSMutableArray *navs = [NSMutableArray array];
        for (NSUInteger i = 0; i < tabs.count; i++) {
            UINavigationController *nav = [UINavigationController new];
            nav.delegate = self;
            nav.tabBarItem = [[UITabBarItem alloc] initWithTitle:tabs[i][@"label"] image:[UIImage systemImageNamed:tabs[i][@"glyph"]] tag:(NSInteger)i];
            IchorLeaf *root = [self leaf:@"" root:YES];
            root.navigationItem.title = tabs[i][@"label"];
            UILabel *name = [UILabel new];
            name.text = tabs[i][@"label"];
            name.font = [UIFont preferredFontForTextStyle:UIFontTextStyleHeadline];
            name.alpha = 0;
            root.navigationItem.titleView = name;
            root.stage.name = name;
            nav.viewControllers = @[root];
            [navs addObject:nav];
        }
        _tabs.viewControllers = navs;
        [self hold:_tabs];
    }
    for (NSUInteger i = 0; i < tabs.count; i++) {
        NSInteger count = [tabs[i][@"count"] integerValue];
        NSString *badge = count > 0 ? @(count).stringValue : nil;
        UITabBarItem *item = [(UINavigationController *)_tabs.viewControllers[i] tabBarItem];
        if (item.badgeValue != badge && ![item.badgeValue isEqualToString:badge]) item.badgeValue = badge;
    }
    NSUInteger chosen = MIN([_bars[@"chosen"] unsignedIntegerValue], tabs.count - 1);
    if (_tabs.selectedIndex != chosen) {
        _before = [_surface snapshotViewAfterScreenUpdates:NO];
        _tabs.selectedIndex = chosen;
    }
    UINavigationController *nav = _tabs.viewControllers[chosen];
    // A page that still moves is waited for.
    if (nav.transitionCoordinator) {
        if (_waits) return;
        _waits = YES;
        [nav.transitionCoordinator animateAlongsideTransition:nil completion:^(id<UIViewControllerTransitionCoordinatorContext> done) { (void)done; self->_waits = NO; [self arrangeSoon]; }];
        return;
    }
    [self walk:nav to:trail];
    [self dress:(IchorLeaf *)nav.topViewController];
    [nav.view layoutIfNeeded];
    [self stood];
}
// The page that was due is drawn, once the system has turned to it.
- (void)stood {
    if (!_turns) return;
    _turns = NO;
    [_surface stand];
}
// Between a page with the bars and one with none, as one picture.
- (void)fade {
    if (UIApplication.sharedApplication.applicationState != UIApplicationStateActive || UIAccessibilityIsReduceMotionEnabled()) return;
    UIView *was = [self.view snapshotViewAfterScreenUpdates:NO];
    if (!was) return;
    was.userInteractionEnabled = NO;
    was.layer.zPosition = 1;
    [self.view addSubview:was];
    [UIView animateWithDuration:0.28 delay:0 options:UIViewAnimationOptionCurveEaseOut animations:^{ was.alpha = 0; } completion:^(BOOL done) { (void)done; [was removeFromSuperview]; }];
}
// Slides pages in and out until the bars show the way that the page tells.
- (void)walk:(UINavigationController *)nav to:(NSArray<NSString *> *)trail {
    IchorLeaf *on = [self drawn];
    NSArray<IchorLeaf *> *stack = nav.viewControllers;
    // The first one is the place itself.
    NSUInteger same = 1;
    while (same < stack.count && same < trail.count && [stack[same].key isEqualToString:trail[same]]) same++;
    BOOL here = on.navigationController == nav;
    if (same == stack.count && same == trail.count) {
        if (on == nav.topViewController) return;
        if (on != _bare) [self leave:on];
        [self bring:(IchorLeaf *)nav.topViewController at:on != _bare];
        if (on.navigationController && on.navigationController != nav) [on.navigationController popToRootViewControllerAnimated:NO];
        return;
    }
    NSMutableArray<IchorLeaf *> *next = [[stack subarrayWithRange:NSMakeRange(0, same)] mutableCopy];
    for (NSUInteger i = same; i < trail.count; i++) [next addObject:[self leaf:trail[i] root:NO]];
    if (on != _bare) [self leave:on];
    [self dress:next.lastObject];
    _arranging = YES;
    if (same == trail.count) {
        [nav popToViewController:next.lastObject animated:here];
        [self bring:next.lastObject at:NO];
    } else {
        [self draw:next.lastObject];
        if (next.count == stack.count + 1 && same == stack.count) [nav pushViewController:next.lastObject animated:here];
        else [nav setViewControllers:next animated:here];
    }
    _arranging = NO;
}
// Back on a page that was left. Its picture stays until it is drawn at the place where it was. At `once`, two
// frames later, when it is not its own picture: a page that was never in sight is not there yet in the first of them.
- (void)bring:(IchorLeaf *)leaf at:(BOOL)once {
    IchorStage *stage = leaf.stage;
    stage.returns = stage.picture != nil;
    [self draw:leaf];
    [leaf.view layoutIfNeeded];
    _turns = NO;
    [_surface stand];
    if (stage.returns && stage.gone > 0.5) [_surface send:Reach mods:0 a:0 b:fixed(stage.gone / Scale) text:nil];
    stage.returns = NO;
    [stage follow];
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (once ? 34 : 60) * NSEC_PER_MSEC), dispatch_get_main_queue(), ^{ if (stage.surface) stage.picture = nil; });
}
- (void)dress:(IchorLeaf *)leaf {
    leaf.navigationItem.title = _bars[@"title"];
    leaf.view.backgroundColor = ground(_bars);
    NSArray<NSDictionary *> *acts = _bars[@"acts"];
    NSMutableArray *items = [NSMutableArray array];
    NSMutableString *key = [NSMutableString string];
    for (NSUInteger i = 0; i < acts.count; i++) {
        NSDictionary *act = acts[i];
        [key appendFormat:@"%@|%@|%@|%@;", act[@"label"], act[@"glyph"], act[@"main"], act[@"off"]];
        __weak IchorViewController *me = self;
        UIAction *does = [UIAction actionWithTitle:act[@"label"] image:nil identifier:nil handler:^(UIAction *it) { (void)it; [me did:DidAct at:(int32_t)i]; }];
        UIBarButtonItem *item = [[UIBarButtonItem alloc] initWithPrimaryAction:does];
        if ([act[@"glyph"] length]) {
            item.image = [UIImage systemImageNamed:act[@"glyph"]];
            item.accessibilityLabel = act[@"label"];
        }
        item.enabled = ![act[@"off"] boolValue];
        if ([act[@"main"] boolValue]) {
            item.style = UIBarButtonItemStyleDone;
            if (@available(iOS 26.0, *)) item.style = UIBarButtonItemStyleProminent;
        }
        // The system starts at the end.
        [items insertObject:item atIndex:0];
    }
    if ([leaf.dress isEqualToString:key]) return;
    leaf.dress = key;
    leaf.navigationItem.rightBarButtonItems = items;
}

// What someone does with them.

- (void)did:(uint32_t)what at:(int32_t)at {
    [_surface send:Did mods:what a:at b:0 text:nil];
}
// The page in sight is gone before the new place is told, so its picture is taken here.
- (BOOL)tabBarController:(UITabBarController *)tabs shouldSelectViewController:(UIViewController *)view {
    _before = view != tabs.selectedViewController ? [_surface snapshotViewAfterScreenUpdates:NO] : nil;
    // Until it is drawn a place shows the one before it: not nothing, and not how it was long ago.
    IchorLeaf *next = (IchorLeaf *)[(UINavigationController *)view topViewController];
    if (_before) {
        UIView *still = [_surface snapshotViewAfterScreenUpdates:NO];
        still.frame = _surface.frame;
        next.stage.picture = still;
    }
    return YES;
}
- (void)tabBarController:(UITabBarController *)tabs didSelectViewController:(UIViewController *)view {
    NSUInteger at = [tabs.viewControllers indexOfObject:view];
    if (at == [_bars[@"chosen"] unsignedIntegerValue]) return;
    [self pick];
    [self did:DidTab at:(int32_t)at];
}
// The finger or the button went back. The page is told, and takes the stage where it was.
- (void)navigationController:(UINavigationController *)nav didShowViewController:(UIViewController *)view animated:(BOOL)animated {
    (void)animated;
    if (_arranging || nav != _tabs.selectedViewController) return;
    NSUInteger had = [_bars[@"trail"] count];
    IchorLeaf *on = [self drawn];
    if (on == view || [nav.viewControllers containsObject:on] || nav.viewControllers.count >= had) return;
    _telling = YES;
    for (NSUInteger i = nav.viewControllers.count; i < had; i++) [_surface send:Did mods:DidBack a:0 b:0 text:nil];
    _telling = NO;
    _turns = YES;
    [self arrange];
}

// The question before a deed.

- (void)ask:(id)asks {
    NSDictionary *q = [asks isKindOfClass:NSDictionary.class] ? asks : nil;
    NSString *key = q ? [NSString stringWithFormat:@"%@\n%@", q[@"title"], q[@"detail"]] : nil;
    if (key == _asked || [key isEqualToString:_asked]) return;
    _asked = key;
    if (_question) { [_question dismissViewControllerAnimated:YES completion:nil]; _question = nil; }
    if (!q) return;
    _question = [UIAlertController alertControllerWithTitle:q[@"title"] message:q[@"detail"] preferredStyle:UIAlertControllerStyleAlert];
    __weak IchorViewController *me = self;
    [_question addAction:[UIAlertAction actionWithTitle:@"Cancel" style:UIAlertActionStyleCancel handler:^(UIAlertAction *it) { (void)it; [me answered:DidNo]; }]];
    UIAlertAction *yes = [UIAlertAction actionWithTitle:q[@"act"] style:[q[@"grave"] boolValue] ? UIAlertActionStyleDestructive : UIAlertActionStyleDefault handler:^(UIAlertAction *it) { (void)it; [me answered:DidYes]; }];
    [_question addAction:yes];
    [self presentViewController:_question animated:YES completion:nil];
}
- (void)answered:(uint32_t)what {
    _question = nil;
    _asked = nil;
    [self did:what at:0];
}

// What the hand feels.

- (void)wake {
    if (!CHHapticEngine.capabilitiesForHardware.supportsHaptics) return;
    _hand = [[CHHapticEngine alloc] initAndReturnError:nil];
    _hand.playsHapticsOnly = YES;
    _hand.autoShutdownEnabled = YES;
    __weak CHHapticEngine *hand = _hand;
    _hand.resetHandler = ^{ [hand startAndReturnError:nil]; };
    [_hand startWithCompletionHandler:nil];
}
- (void)pick { [_pick selectionChanged]; [_pick prepare]; }
- (void)chose { [self pick]; }
// What the ear hears with it. The switch on the side of the phone keeps it quiet.
- (void)hear:(NSString *)name after:(double)ms {
    static NSMutableDictionary<NSString *, NSNumber *> *known;
    if (!known) known = [NSMutableDictionary dictionary];
    if (!known[name]) {
        NSURL *file = [NSBundle.mainBundle URLForResource:name withExtension:@"wav"];
        SystemSoundID made = 0;
        if (file) AudioServicesCreateSystemSoundID((__bridge CFURLRef)file, &made);
        known[name] = @(made);
    }
    SystemSoundID sound = known[name].unsignedIntValue;
    // The tick of the system's own wheels, such as the one for a date.
    if ([name isEqualToString:@"tick"]) sound = 1157;
    if (!sound) return;
    // Not on the main queue: a frame that takes long would hold up the next tick.
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(ms * NSEC_PER_MSEC)), dispatch_get_global_queue(QOS_CLASS_USER_INTERACTIVE, 0), ^{ AudioServicesPlaySystemSound(sound); });
}
- (void)feel:(NSDictionary *)feel {
    for (NSDictionary *one in feel[@"sounds"]) [self hear:one[@"name"] after:[one[@"at"] doubleValue]];
    NSString *name = feel[@"name"];
    NSArray<NSDictionary *> *beats = feel[@"beats"];
    if (!beats.count) {
        if ([name hasSuffix:@"Success"]) [_tell notificationOccurred:UINotificationFeedbackTypeSuccess];
        else if ([name hasSuffix:@"Warning"]) [_tell notificationOccurred:UINotificationFeedbackTypeWarning];
        else if ([name hasSuffix:@"Error"]) [_tell notificationOccurred:UINotificationFeedbackTypeError];
        else [self pick];
        return;
    }
    if (!_hand) [self wake];
    NSMutableArray *events = [NSMutableArray array];
    for (NSDictionary *b in beats) {
        double lasts = [b[@"lasts"] doubleValue] / 1000;
        NSArray *how = @[[[CHHapticEventParameter alloc] initWithParameterID:CHHapticEventParameterIDHapticIntensity value:[b[@"hard"] floatValue]],
                         [[CHHapticEventParameter alloc] initWithParameterID:CHHapticEventParameterIDHapticSharpness value:[b[@"sharp"] floatValue]]];
        [events addObject:lasts > 0
            ? [[CHHapticEvent alloc] initWithEventType:CHHapticEventTypeHapticContinuous parameters:how relativeTime:[b[@"at"] doubleValue] / 1000 duration:lasts]
            : [[CHHapticEvent alloc] initWithEventType:CHHapticEventTypeHapticTransient parameters:how relativeTime:[b[@"at"] doubleValue] / 1000]];
    }
    CHHapticPattern *pattern = [[CHHapticPattern alloc] initWithEvents:events parameters:@[] error:nil];
    if (!pattern) return;
    CHHapticEngine *hand = _hand;
    [hand startWithCompletionHandler:^(NSError *wrong) {
        if (wrong) return;
        [[hand createPlayerWithPattern:pattern error:nil] startAtTime:CHHapticTimeImmediate error:nil];
    }];
}
@end
