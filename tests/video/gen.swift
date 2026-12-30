// SPDX-License-Identifier: BSD-2-Clause-Patent
import AVFoundation
let W = Int(CommandLine.arguments[3])!, H = Int(CommandLine.arguments[4])!
// gen FILE h264|hevc WIDTH HEIGHT: 120 frames, a moving bar and a frame-dependent grey level: the decoder can be checked by luma.
let out = URL(fileURLWithPath: CommandLine.arguments[1]); let codec: AVVideoCodecType = CommandLine.arguments[2] == "hevc" ? .hevc : .h264
try? FileManager.default.removeItem(at: out)
let w = try! AVAssetWriter(outputURL: out, fileType: .mp4)
let i = AVAssetWriterInput(mediaType: .video, outputSettings: [AVVideoCodecKey: codec, AVVideoWidthKey: W, AVVideoHeightKey: H, AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: 1000000]])
let a = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: i, sourcePixelBufferAttributes: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_420YpCbCr8BiPlanarVideoRange, kCVPixelBufferWidthKey as String: W, kCVPixelBufferHeightKey as String: H])
w.add(i); w.startWriting(); w.startSession(atSourceTime: .zero)
for n in 0..<120 {
  while !i.isReadyForMoreMediaData { usleep(1000) }
  var p: CVPixelBuffer?; CVPixelBufferPoolCreatePixelBuffer(nil, a.pixelBufferPool!, &p); let b = p!
  CVPixelBufferLockBaseAddress(b, [])
  let y = CVPixelBufferGetBaseAddressOfPlane(b, 0)!.assumingMemoryBound(to: UInt8.self), s = CVPixelBufferGetBytesPerRowOfPlane(b, 0)
  for r in 0..<H { memset(y + r*s, Int32(40 + n), W); memset(y + r*s + (n*8) % (W-80), 220, 64) }
  memset(CVPixelBufferGetBaseAddressOfPlane(b, 1)!, 128, CVPixelBufferGetBytesPerRowOfPlane(b, 1)*(H/2))
  CVPixelBufferUnlockBaseAddress(b, []); a.append(b, withPresentationTime: CMTime(value: CMTimeValue(n), timescale: 30))
}
i.markAsFinished(); let g = DispatchSemaphore(value: 0); w.finishWriting { g.signal() }; g.wait(); print(w.status.rawValue, w.error as Any)
