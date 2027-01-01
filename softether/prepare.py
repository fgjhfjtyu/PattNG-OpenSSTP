#!/usr/bin/env python3
"""Prepare the external SoftEther Android module for this app's AGP/Kotlin versions."""
from __future__ import annotations
import pathlib
import re
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: prepare-softether-module.py <path-to-SoftEther-Android-Module>")
root = pathlib.Path(sys.argv[1]).resolve()
gradle_file = root / "build.gradle"
cmake = root / "src/main/cpp/CMakeLists.txt"

for required in (gradle_file, cmake, root / "src/main/java/vn/unlimit/softether/client/SoftEtherClient.kt"):
    if not required.is_file():
        raise SystemExit(f"SoftEther Android module is incomplete; missing: {required}")

# AGP 9 has built-in Kotlin: applying the Kotlin Android plugin fails the build.
text = gradle_file.read_text(encoding="utf-8")
text = re.sub(r"(?m)^.*(org\.jetbrains\.kotlin\.android|kotlin-android).*\n", "", text)
gradle_file.write_text(text, encoding="utf-8")

# Prevent the upstream native-test library from being included in the ordinary app build.
# It is not part of the application's data path and may require platform-specific test helpers.
cmake_text = cmake.read_text(encoding="utf-8")
test_target_pattern = re.compile(r"add_library\(\s*softether_test\s+SHARED(?!\s+EXCLUDE_FROM_ALL)")
if test_target_pattern.search(cmake_text):
    cmake_text = test_target_pattern.sub("add_library(softether_test SHARED EXCLUDE_FROM_ALL", cmake_text, count=1)
    cmake.write_text(cmake_text, encoding="utf-8")
    print("Excluded upstream native-test shared library from standard APK builds.")

# The upstream CMake file puts the raw OpenSSL source headers first, but OpenSSL 3.x
# requires a generated configuration.h. Prefer the ABI-specific installed headers produced
# by build-openssl-android.sh, while retaining the upstream source headers as fallback.
cmake_text = cmake.read_text(encoding="utf-8")
old_include_block = """include_directories(
    ${CMAKE_CURRENT_SOURCE_DIR}/softether-core/include
    ${CMAKE_CURRENT_SOURCE_DIR}/openssl/include
)"""
new_include_block = """include_directories(
    ${OPENSSL_ROOT}/include
    ${CMAKE_CURRENT_SOURCE_DIR}/softether-core/include
    ${CMAKE_CURRENT_SOURCE_DIR}/openssl/include
)"""
if "${OPENSSL_ROOT}/include" not in cmake_text:
    if old_include_block not in cmake_text:
        raise SystemExit("Could not patch OpenSSL include order in upstream CMakeLists.txt")
    cmake_text = cmake_text.replace(old_include_block, new_include_block, 1)
    cmake.write_text(cmake_text, encoding="utf-8")
    print("Configured CMake to prefer ABI-specific generated OpenSSL headers.")

# Keep native source and license files intact. The consuming root project supplies the
# compileSdk/minSdk/targetSdk extra properties expected by this library's original build file.
print(f"Prepared native SoftEther module at: {root}")
