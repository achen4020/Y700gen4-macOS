// SPDX-License-Identifier: BSD-2-Clause-Patent
import AVFoundation
import VideoToolbox
// hwdec FILE [any]: decode every frame with a REQUIRED hardware decoder and check the grey level gen.swift wrote (40+n).
setvbuf(stdout, nil, _IONBF, 0)
let any = CommandLine.arguments.count > 2
let asset = AVURLAsset(url: URL(fileURLWithPath: CommandLine.arguments[1]))
let sem = DispatchSemaphore(value: 0); var tr: AVAssetTrack?; var fmt: CMFormatDescription?
Task { tr = try? await asset.loadTracks(withMediaType: .video).first; fmt = try? await tr?.load(.formatDescriptions).first; sem.signal() }; sem.wait()
guard let track = tr, let f = fmt else { print("no track"); exit(2) }
print("codec", String(format: "%08x", CMFormatDescriptionGetMediaSubType(f)), "hw supported", VTIsHardwareDecodeSupported(CMFormatDescriptionGetMediaSubType(f)))
let spec = any ? nil : [kVTVideoDecoderSpecification_RequireHardwareAcceleratedVideoDecoder: true] as CFDictionary
var s: VTDecompressionSession?
let attr = [kCVPixelBufferPixelFormatTypeKey: kCVPixelFormatType_420YpCbCr8BiPlanarVideoRange, kCVPixelBufferIOSurfacePropertiesKey: [:]] as CFDictionary
let e = VTDecompressionSessionCreate(allocator: nil, formatDescription: f, decoderSpecification: spec, imageBufferAttributes: attr, outputCallback: nil, decompressionSessionOut: &s)
guard e == 0, let d = s else { print("session create failed", e); exit(3) }
var v: CFTypeRef?; VTSessionCopyProperty(d, key: kVTDecompressionPropertyKey_UsingHardwareAcceleratedVideoDecoder, allocator: nil, valueOut: &v); print("using hardware:", v as Any)
let r = try! AVAssetReader(asset: asset); let o = AVAssetReaderTrackOutput(track: track, outputSettings: nil); r.add(o); r.startReading()
var ok = 0, bad = 0, err = 0; let lock = NSLock(); let t0 = Date()
while let b = o.copyNextSampleBuffer() {
  if CMSampleBufferGetNumSamples(b) == 0 { continue }
  let rc = VTDecompressionSessionDecodeFrame(d, sampleBuffer: b, flags: [._EnableAsynchronousDecompression], infoFlagsOut: nil) { st, _, img, pts, _ in
    lock.lock(); defer { lock.unlock() }
    guard st == 0, let p = img else { err += 1; if err < 4 { print("frame error", st) }; return }
    CVPixelBufferLockBaseAddress(p, .readOnly); defer { CVPixelBufferUnlockBaseAddress(p, .readOnly) }
    let n = Int((pts.seconds * 30).rounded()), y = CVPixelBufferGetBaseAddressOfPlane(p, 0)!.assumingMemoryBound(to: UInt8.self), w = CVPixelBufferGetBytesPerRowOfPlane(p, 0)
    let W = CVPixelBufferGetWidth(p), H = CVPixelBufferGetHeight(p), x = ((n*8) % (W-80) + W/2) % W, bar = (n*8) % (W-80) + 32
    let g = [H/12, H/2, H*11/12].map { Int(y[$0*w + x]) }, h = Int(y[H/2*w + bar])
    if g.allSatisfy({ abs($0 - 40 - n) <= 4 }) && abs(h - 220) <= 8 { ok += 1 } else { bad += 1; if bad < 4 { print("frame", n, "luma", g, "bar", h) } }
  }
  if rc != 0 { err += 1; if err < 4 { print("submit", rc) } }
}
VTDecompressionSessionWaitForAsynchronousFrames(d); let dt = Date().timeIntervalSince(t0)
print("frames ok \(ok) wrong \(bad) errors \(err) in \(String(format: "%.2f", dt)) s"); exit(ok > 0 && bad + err == 0 ? 0 : 1)
