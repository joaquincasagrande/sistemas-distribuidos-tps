CXX = g++
CXXFLAGS = -std=c++17 -Wall -Wextra
LDFLAGS = -lws2_32

all: maestro.exe esclavo.exe

maestro.exe: maestro.cpp
	$(CXX) $(CXXFLAGS) maestro.cpp -o maestro.exe $(LDFLAGS)

esclavo.exe: esclavo.cpp
	$(CXX) $(CXXFLAGS) esclavo.cpp -o esclavo.exe $(LDFLAGS)

clean:
	del /f /q maestro.exe esclavo.exe