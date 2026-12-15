# Makefile - C++ derleme
#   make          -> build/polymul (ölçüm programı)
#   make test     -> testleri derler ve çalıştırır
#   make build/dump -> dogrulama icin tum katsayilari yazan program
#   make clean
# CXX: make varsayilani olan sistem derleyicisi `c++` kullanilir
# (macOS: Apple clang, Linux: genelde g++). Baska derleyici icin: make CXX=g++-14
CXXFLAGS ?= -std=c++17 -O2 -Wall -Wextra -pedantic

LIB_SRC  = Polynomial.cpp NaiveMultiplier.cpp FFTMultiplier.cpp
HEADERS  = Polynomial.hpp Multiplier.hpp PolynomialGenerator.hpp

all: build/polymul

build/polymul: main.cpp $(LIB_SRC) $(HEADERS)
	@mkdir -p build
	$(CXX) $(CXXFLAGS) main.cpp $(LIB_SRC) -o $@

build/dump: dump.cpp $(LIB_SRC) $(HEADERS)
	@mkdir -p build
	$(CXX) $(CXXFLAGS) dump.cpp $(LIB_SRC) -o $@

build/tests: tests.cpp $(LIB_SRC) $(HEADERS)
	@mkdir -p build
	$(CXX) $(CXXFLAGS) tests.cpp $(LIB_SRC) -o $@

test: build/tests
	./build/tests

clean:
	rm -rf build

.PHONY: all test clean
