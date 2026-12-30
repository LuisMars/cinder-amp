cd "$(dirname "$0")"
gcc -O3 -march=native -ffast-math -fno-finite-math-only -shared -fPIC engine.c -o libeng.so -lm
clang --target=wasm32 -O3 -ffast-math -fno-finite-math-only -msimd128 -nostdlib -Wl,--no-entry -Wl,--strip-all -o engine.wasm engine.c && node -e "require('fs').writeFileSync('../web/engine.js','const ENGINE=\"'+require('fs').readFileSync('engine.wasm').toString('base64')+'\";')"
cp parts.js guide.js ../web/; node dump.js
