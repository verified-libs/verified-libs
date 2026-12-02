/* GenMC shim (C++20): libstdc++'s <bits/atomic_wait.h> holds the code of
 * std::atomic<T>::wait/notify (futex, or a mutex and a condition variable),
 * which needs the POSIX thread layer that GenMC's pthread.h does not have.
 * The queues under test never wait or notify, so only the names that
 * <bits/atomic_base.h> and <bits/shared_ptr_atomic.h> refer to are declared here, never defined: a queue
 * that called wait() or notify_*() would fail to link, not run unchecked. */
#ifndef _GLIBCXX_ATOMIC_WAIT_H
#define _GLIBCXX_ATOMIC_WAIT_H 1
namespace std {
template<typename _Tp, typename _ValFn>
void __atomic_wait_address_v(const _Tp* __addr, _Tp __old, _ValFn __vfn) noexcept;
template<typename _Tp>
void __atomic_notify_address(const _Tp* __addr, bool __all) noexcept;
namespace __detail { inline void __thread_relax() noexcept {} }   // std::atomic<shared_ptr> only
}
#endif
