// SPDX-License-Identifier: BSD-2-Clause-Patent
ObjC.import("CoreGraphics");var d=$.CGMainDisplayID();var m=$.CGDisplayCopyDisplayMode(d);
[$.CGDisplayModeGetWidth(m)+"x"+$.CGDisplayModeGetHeight(m),"px"+$.CGDisplayModeGetPixelWidth(m)+"x"+$.CGDisplayModeGetPixelHeight(m),$.CGDisplayModeGetRefreshRate(m)+"Hz","rot "+$.CGDisplayRotation(d),"bounds "+$.CGDisplayPixelsWide(d)+"x"+$.CGDisplayPixelsHigh(d)].join(" ")
