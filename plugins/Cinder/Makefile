NAME = Cinder
FILES_DSP = Plugin.cpp
FILES_UI = UI.cpp
USE_FILE_BROWSER = true
include ../../Makefile.plugins.mk
CXXFLAGS += -std=gnu++17
BUILD_CXX_FLAGS += -std=gnu++17 -O3 -ffast-math -fno-finite-math-only
TARGETS += vst3 clap
all: $(TARGETS)
ifeq ($(WINDOWS),true)
BUILD_CXX_FLAGS += -Wa,-muse-unaligned-vector-move
endif
