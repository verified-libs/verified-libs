// One compile attempt: read() with a non-trivial T (std::string).
#include <string.h>
#include <string>
#include "deaod/spsc_queue.hpp"
int main()
{
    deaod::spsc_queue<std::string, 8> q;
    std::string s[2] = { "a", "b" };
    q.write(2, s);
    std::string d[2];
    return (int)q.read(2, d);
}
