// Runs fn(i) for i in 0..n on all processor cores.
#pragma once
#include <atomic>
#include <thread>
#include <vector>
template <class F> void parallelFor(int n, F fn) {
    std::atomic<int> next{0}; std::vector<std::thread> pool; int k = std::max(1u, std::thread::hardware_concurrency());
    for (int t = 0; t < k; t++) pool.emplace_back([&] { for (int i; (i = next++) < n;) fn(i); });
    for (auto& t : pool) t.join();
}
