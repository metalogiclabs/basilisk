set -eu
sed '/double c = std::atan2/a\    std::cout << a << " " << b << " " << c << " " << (c - (b-a)) * std::cos(b) << " ";' src/simulation/environment/eclipse/eclipse.cpp > trace.cpp
for pair in x86:g++ arm:aarch64-linux-gnu-g++ rv:riscv64-linux-gnu-g++; do
  name=${pair%:*}
  tool=${pair#*:}
  "$tool" -std=c++17 -O3 -ffunction-sections -fdata-sections -I/usr/include/eigen3 -Isrc -Isrc/simulation/environment/eclipse -static -Wl,--gc-sections "$name"/*.o trace.cpp -o "$name-trace"
done
python3 -u audit/trace.py

