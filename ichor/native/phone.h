// Ichor on an iPhone. The app's own library has to export the five functions of a page, see [[Phone]].
#import <UIKit/UIKit.h>
#import <stdbool.h>
#import <stdint.h>

uint64_t ichor_phone_open(void);
void ichor_phone_close(uint64_t page);
uint32_t ichor_phone_event(uint64_t page, uint32_t kind, uint32_t mods, int32_t a, int32_t b, uint64_t at_ns, bool dark,
    bool calm, const uint8_t *text, size_t text_len);
uint64_t ichor_phone_says(uint64_t page, uint8_t *out, size_t room);
uint64_t ichor_phone_reach(uint64_t page);
int32_t blood_last_trap_code(void);
const char *blood_last_trap_msg(void);

@interface IchorViewController : UIViewController
/// The page, or 0 before it was drawn for the first time.
@property(nonatomic, readonly) uint64_t page;
/// Draws again: something outside of the page changed what it shows.
- (void)look;
/// The page was made, and nothing is drawn yet. For a subclass.
- (void)opened;
@end
