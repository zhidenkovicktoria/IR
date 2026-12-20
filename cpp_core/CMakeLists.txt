cmake_minimum_required(VERSION 3.10)
project(ir_core CXX)

set(CMAKE_CXX_STANDARD 17)

add_library(ir_index STATIC src/index.cpp src/tokenizer.cpp)
target_include_directories(ir_index PUBLIC include)

add_executable(indexer src/indexer_main.cpp)
target_link_libraries(indexer ir_index)

add_executable(searcher src/search_main.cpp)
target_link_libraries(searcher ir_index)
