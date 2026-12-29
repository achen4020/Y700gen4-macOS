// SPDX-License-Identifier: BSD-2-Clause-Patent
import AVFoundation
// 120 frames, 1280x720, a moving bar and a frame-dependent grey level: the decoder can be checked by luma.
let out = URL(fileURLWithPath: CommandLine.arguments[1]); let codec: AVVideoCodecType = CommandLine.arguments[2] == "hevc" ? .hevc : .h264
try? FileManager.default.removeItem(at: out)
let w = try! AVAssetWriter(outputURL: out, fileType: .mp4)
let i = AVAssetWriterInput(mediaType: .video, outputSettings: [AVVideoCodecKey: codec, AVVideoWidthKey: 1280, AVVideoHeightKey: 720, AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: 1000000]])
let a = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: i, sourcePixelBufferAttributes: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_420YpCbCr8BiPlanarVideoRange, kCVPixelBufferWidthKey as String: 1280, kCVPixelBufferHeightKey as String: 720])
w.add(i); w.startWriting(); w.startSession(atSourceTime: .zero)
for n in 0..<120 {
  while !i.isReadyForMoreMediaData { usleep(1000) }
  var p: CVPixelBuffer?; CVPixelBufferPoolCreatePixelBuffer(nil, a.pixelBufferPool!, &p); let b = p!
  CVPixelBufferLockBaseAddress(b, [])
  let y = CVPixelBufferGetBaseAddressOfPlane(b, 0)!.assumingMemoryBound(to: UInt8.self), s = CVPixelBufferGetBytesPerRowOfPlane(b, 0)
  for r in 0..<720 { memset(y + r*s, Int32(40 + n), 1280); memset(y + r*s + (n*8) % 1200, 220, 64) }
  memset(CVPixelBufferGetBaseAddressOfPlane(b, 1)!, 128, CVPixelBufferGetBytesPerRowOfPlane(b, 1)*360)
  CVPixelBufferUnlockBaseAddress(b, []); a.append(b, withPresentationTime: CMTime(value: CMTimeValue(n), timescale: 30))
}
i.markAsFinished(); let g = DispatchSemaphore(value: 0); w.finishWriting { g.signal() }; g.wait(); print(w.status.rawValue, w.error as Any)
