/* Asciiverse, Windows only: what the games use from POSIX that MinGW's C
   library lacks. Included before every source file (-include). */
#ifndef AV_WIN_COMPAT_H
#define AV_WIN_COMPAT_H
#ifdef _WIN32
#include <stdlib.h>
/* srandom()/random(): the C library's rand(), whose range (0 to 32767)
   is enough for the games' "random() % n" */
#define srandom(s) srand((unsigned)(s))
#define random() rand()
#endif
#endif
