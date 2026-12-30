CXX ?= g++
STATIC ?= 0
OPTFLAGS ?= -O2

CXXFLAGS := -std=c++20 $(OPTFLAGS) -Wall -Wextra -Wpedantic -pthread -Isrc -DBIBLE_PLATFORM_LINUX=1
LDFLAGS := -pthread

ifeq ($(STATIC),1)
	CXXFLAGS += -ffunction-sections -fdata-sections
	LDFLAGS += -static -Wl,--gc-sections
endif

CORE_SRCS := \
	src/data/bible_lang_data.cpp \
	src/text/utf8.cpp \
	src/text/word_wrap.cpp \
	src/state/app_state.cpp \
	src/search/ru_stemmer.cpp \
	src/search/search_engine.cpp \
	src/tui/terminal.cpp \
	src/tui/font_zoom_linux.cpp \
	src/tui/input.cpp \
	src/tui/app.cpp

BUILD_DIR := build
CORE_OBJS := $(patsubst %.cpp,$(BUILD_DIR)/%.o,$(CORE_SRCS))
HEADERS := $(wildcard src/*.hpp src/*/*.hpp)

.PHONY: all clean

all: $(BUILD_DIR)/bible

$(BUILD_DIR)/%.o: %.cpp $(HEADERS)
	@mkdir -p $(dir $@)
	$(CXX) $(CXXFLAGS) -c $< -o $@

$(BUILD_DIR)/bible: $(CORE_OBJS) $(BUILD_DIR)/src/main.o
	$(CXX) $(CXXFLAGS) $^ $(LDFLAGS) -o $@

clean:
	rm -rf $(BUILD_DIR)
