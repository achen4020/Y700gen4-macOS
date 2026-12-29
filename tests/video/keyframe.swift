// SPDX-License-Identifier: BSD-2-Clause-Patent
// Encodes 60 frames in hardware and asks for a key frame at frame 30. Prints which frames came out as key frames.
import Foundation
import VideoToolbox

final class Out { var keys: [Int] = []; var frames = 0; var bad = 0; let lock = NSLock() }

func run(_ name: String, _ codec: CMVideoCodecType, force: Bool) -> Bool {
  let w: Int32 = 1280, h: Int32 = 720
  var s: VTCompressionSession?
  let spec = [kVTVideoEncoderSpecification_RequireHardwareAcceleratedVideoEncoder: true] as CFDictionary
  let rc = VTCompressionSessionCreate(allocator: nil, width: w, height: h, codecType: codec, encoderSpecification: spec,
    imageBufferAttributes: nil, compressedDataAllocator: nil, outputCallback: nil, refcon: nil, compressionSessionOut: &s)
  guard rc == 0, let s else { print("\(name): no hardware encoder (\(rc))"); return false }
  for (k, v) in [(kVTCompressionPropertyKey_RealTime, true as CFTypeRef), (kVTCompressionPropertyKey_AllowFrameReordering, false as CFTypeRef),
                 (kVTCompressionPropertyKey_MaxKeyFrameInterval, 600 as CFTypeRef), (kVTCompressionPropertyKey_AverageBitRate, 4_000_000 as CFTypeRef)] {
    VTSessionSetProperty(s, key: k, value: v)
  }
  let out = Out()
  for i in 0..<60 {
    var pb: CVPixelBuffer?
    CVPixelBufferCreate(nil, Int(w), Int(h), kCVPixelFormatType_420YpCbCr8BiPlanarVideoRange,
                        [kCVPixelBufferIOSurfacePropertiesKey: [:]] as CFDictionary, &pb)
    guard let pb else { return false }
    CVPixelBufferLockBaseAddress(pb, [])
    for p in 0..<2 {
      let base = CVPixelBufferGetBaseAddressOfPlane(pb, p)!, row = CVPixelBufferGetBytesPerRowOfPlane(pb, p)
      for y in 0..<CVPixelBufferGetHeightOfPlane(pb, p) { memset(base + y * row, p == 1 ? 128 : Int32(16 + (y + i * 4) % 200), row) }
    }
    CVPixelBufferUnlockBaseAddress(pb, [])
    let options = force && i == 30 ? [kVTEncodeFrameOptionKey_ForceKeyFrame: true] as CFDictionary : nil
    let e = VTCompressionSessionEncodeFrame(s, imageBuffer: pb, presentationTimeStamp: CMTime(value: Int64(i), timescale: 60),
      duration: .invalid, frameProperties: options, infoFlagsOut: nil) { status, _, sample in
      out.lock.lock(); defer { out.lock.unlock() }
      guard status == 0, let sample else { out.bad += 1; return }
      out.frames += 1
      let a = CMSampleBufferGetSampleAttachmentsArray(sample, createIfNecessary: false) as? [[CFString: Any]]
      if !(a?.first?[kCMSampleAttachmentKey_NotSync] as? Bool ?? false) { out.keys.append(Int(CMSampleBufferGetPresentationTimeStamp(sample).value)) }
    }
    if e != 0 { out.bad += 1 }
    usleep(16_000)
  }
  VTCompressionSessionCompleteFrames(s, untilPresentationTimeStamp: .invalid)
  VTCompressionSessionInvalidate(s)
  let want = force ? [0, 30] : [0], ok = out.keys.sorted() == want && out.frames == 60 && out.bad == 0
  print("\(name) force=\(force): \(out.frames) frames, \(out.bad) failed, key frames \(out.keys.sorted()), wanted \(want): \(ok ? "PASS" : "FAIL")")
  return ok
}
setvbuf(stdout, nil, _IOLBF, 0)
var ok = true
for (n, c) in [("H.264", kCMVideoCodecType_H264), ("HEVC", kCMVideoCodecType_HEVC)] { for f in [false, true] { ok = run(n, c, force: f) && ok } }
exit(ok ? 0 : 1)
