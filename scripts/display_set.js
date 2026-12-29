// SPDX-License-Identifier: BSD-2-Clause-Patent
// Built-in panel: 952x1520 points at 2x, 120 Hz, landscape (270 degrees), kept across restarts.
ObjC.import("CoreGraphics");ObjC.bindFunction("CFArrayGetCount",["long",["void *"]]);ObjC.bindFunction("CFArrayGetValueAtIndex",["void *",["void *","long"]]);
ObjC.bindFunction("CGDisplayCopyAllDisplayModes",["void *",["unsigned int","id"]]);
["CGDisplayModeGetWidth","CGDisplayModeGetHeight","CGDisplayModeGetPixelWidth"].forEach(function(n){ObjC.bindFunction(n,["unsigned long",["void *"]])});
ObjC.bindFunction("CGDisplaySetDisplayMode",["int",["unsigned int","void *","void *"]]);
ObjC.bindFunction("CGBeginDisplayConfiguration",["int",["void **"]]);ObjC.bindFunction("CGConfigureDisplayWithDisplayMode",["int",["void *","unsigned int","void *","void *"]]);ObjC.bindFunction("CGCompleteDisplayConfiguration",["int",["void *","unsigned int"]]);
var d=$.CGMainDisplayID(),a=$.CGDisplayCopyAllDisplayModes(d,$.NSDictionary.dictionaryWithObjectForKey(true,"kCGDisplayResolution")),hit=null;
for(var i=0;i<$.CFArrayGetCount(a);i++){var m=$.CFArrayGetValueAtIndex(a,i);if($.CGDisplayModeGetWidth(m)==952&&$.CGDisplayModeGetHeight(m)==1520&&$.CGDisplayModeGetPixelWidth(m)==1904)hit=m;}
var out=[];if(!hit)out.push("no 2x mode");else{var c=Ref();out.push("begin "+$.CGBeginDisplayConfiguration(c));out.push("cfg "+$.CGConfigureDisplayWithDisplayMode(c[0],d,hit,null));out.push("commit "+$.CGCompleteDisplayConfiguration(c[0],2));}
delay(3);
$.NSBundle.bundleWithPath("/System/Library/PrivateFrameworks/MonitorPanel.framework").load;
var p=$.NSClassFromString("MPDisplayMgr").sharedMgr.displayWithID(d);
out.push("canRotate "+p.canChangeOrientation+" was "+p.orientation);if(p.canChangeOrientation)p.setOrientation(270);
delay(3);out.push("rotation "+$.CGDisplayRotation(d));out.join("; ")
