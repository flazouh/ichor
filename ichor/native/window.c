// Neither is known outside the Mac yet.
float ichor_system_pinched(void) { return 0.0f; }
void ichor_system_widen(void) {}
void ichor_system_say(const unsigned char *text, unsigned long long len, unsigned long long urgent) { (void)text; (void)len; (void)urgent; }
void ichor_system_menus(const unsigned char *text, unsigned long long len) { (void)text; (void)len; }
void ichor_system_open_menu(const unsigned char *text, unsigned long long len) { (void)text; (void)len; }
unsigned long long ichor_system_chosen(void) { return 0; }
void ichor_system_bar(const unsigned char *text, unsigned long long len) { (void)text; (void)len; }
void ichor_system_touches(float x, float y, float w, float h, float radius) { (void)x; (void)y; (void)w; (void)h; (void)radius; }
void ichor_system_step_back(void) {}
void ichor_system_sound(const unsigned char *name, unsigned long long len, unsigned long long after) { (void)name; (void)len; (void)after; }
unsigned long long ichor_system_is_sheer(void) { return 0; }
unsigned long long ichor_system_asked(void) { return 0; }
