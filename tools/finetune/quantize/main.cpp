// Compress a GGUF model to q4_K_M (or another llama.cpp type) with llama.cpp's own quantizer (Claude, 2026-11-28).
// llama.cpp's llama-quantize tool links its "common" library, which Visual Studio 2022's compiler crashes on
// (an internal compiler error in common/peg-parser.h); this calls the same library function without it.
//   village-quantize <in-f16.gguf> <out.gguf> [q4_K_M|q5_K_M|q6_K|q8_0]
#include <cstdio>
#include <cstring>
#include "llama.h"

int main(int argc, char ** argv) {
    if (argc < 3) {
        std::fprintf(stderr, "usage: %s in.gguf out.gguf [q4_K_M|q5_K_M|q6_K|q8_0]\n", argv[0]);
        return 2;
    }
    const char * type = argc > 3 ? argv[3] : "q4_K_M";
    llama_ftype ftype;
    if      (!std::strcmp(type, "q4_K_M")) ftype = LLAMA_FTYPE_MOSTLY_Q4_K_M;
    else if (!std::strcmp(type, "q5_K_M")) ftype = LLAMA_FTYPE_MOSTLY_Q5_K_M;
    else if (!std::strcmp(type, "q6_K"))   ftype = LLAMA_FTYPE_MOSTLY_Q6_K;
    else if (!std::strcmp(type, "q8_0"))   ftype = LLAMA_FTYPE_MOSTLY_Q8_0;
    else { std::fprintf(stderr, "unknown type %s\n", type); return 2; }

    llama_backend_init();
    llama_model_quantize_params params = llama_model_quantize_default_params();
    params.ftype = ftype;
    const uint32_t rc = llama_model_quantize(argv[1], argv[2], &params);
    llama_backend_free();
    if (rc != 0) { std::fprintf(stderr, "quantize failed (%u)\n", rc); return 1; }
    std::printf("wrote %s (%s)\n", argv[2], type);
    return 0;
}
