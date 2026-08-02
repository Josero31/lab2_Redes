CXX      := g++
CXXFLAGS := -std=c++17 -Wall -Wextra -O2 -Iinclude
SRC      := $(wildcard src/*.cpp)
OBJ      := $(SRC:src/%.cpp=build/%.o)
BIN      := emisor

# La capa de Transmision usa sockets: en Windows (MinGW) hace falta enlazar
# Winsock explicitamente; en Linux/Mac los sockets BSD son parte de libc.
ifeq ($(OS),Windows_NT)
LDLIBS := -lws2_32
BIN    := emisor.exe
else
LDLIBS :=
endif

.PHONY: all clean run

all: $(BIN)

$(BIN): $(OBJ)
	$(CXX) $(CXXFLAGS) -o $@ $^ $(LDLIBS)

build/%.o: src/%.cpp
	@mkdir -p build
	$(CXX) $(CXXFLAGS) -c $< -o $@

run: $(BIN)
	./$(BIN)

clean:
	rm -rf build $(BIN)
