#!/usr/bin/env python3
import usb.core
import usb.util
import time

VENDOR_ID = 0x1fc9
PRODUCT_ID = 0x2016

print("Looking for printer...")

# Find device
device = usb.core.find(idVendor=VENDOR_ID, idProduct=PRODUCT_ID)

if device is None:
    print("Printer not found. Check USB connection.")
    exit(1)

print(f"Printer found!")

# Reset the device
try:
    device.reset()
    print("Device reset")
    time.sleep(1)
except:
    pass

# Detach kernel driver
try:
    if device.is_kernel_driver_active(0):
        device.detach_kernel_driver(0)
        print("Kernel driver detached")
except Exception as e:
    print(f"Detach error: {e}")

# Set configuration
try:
    device.set_configuration()
    print("Configuration set")
except Exception as e:
    print(f"Config error: {e}")

# Claim interface
try:
    usb.util.claim_interface(device, 0)
    print("Interface claimed")
except Exception as e:
    print(f"Claim error: {e}")

# Send ESC/POS commands
print("Sending print commands...")

# Initialize printer
device.write(1, b'\x1b\x40', 1000)
time.sleep(0.1)

# Send text
device.write(1, b'TEST PRINT\n', 1000)
device.write(1, b'=' * 20 + b'\n', 1000)
device.write(1, f'Time: {time.strftime("%Y-%m-%d %H:%M:%S")}\n'.encode(), 1000)
device.write(1, b'\n\n', 1000)

# CRITICAL: Form feed to print
device.write(1, b'\x0c', 1000)
time.sleep(0.1)

# Cut paper
device.write(1, b'\x1d\x56\x00', 1000)

# Release interface
usb.util.release_interface(device, 0)

print("Done! Check printer.")