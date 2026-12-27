import Foundation; import Vision; import CoreImage; import AppKit
// usage: seg <inDir> <outDir>  -> writes a grey person mask PNG for every image in inDir
let a = CommandLine.arguments; let fm = FileManager.default
let ctx = CIContext()
let files = try fm.contentsOfDirectory(atPath: a[1]).filter { $0.hasSuffix(".png") || $0.hasSuffix(".jpg") }.sorted()
let req = VNGeneratePersonSegmentationRequest(); req.qualityLevel = .accurate; req.outputPixelFormat = kCVPixelFormatType_OneComponent8
for f in files {
  autoreleasepool {
    let url = URL(fileURLWithPath: a[1] + "/" + f)
    guard let img = CIImage(contentsOf: url) else { return }
    let h = VNImageRequestHandler(ciImage: img, options: [:])
    try? h.perform([req])
    guard let pb = req.results?.first?.pixelBuffer else { return }
    var m = CIImage(cvPixelBuffer: pb)
    m = m.transformed(by: CGAffineTransform(scaleX: img.extent.width / m.extent.width, y: img.extent.height / m.extent.height))
    let out = URL(fileURLWithPath: a[2] + "/" + (f as NSString).deletingPathExtension + ".png")
    try? ctx.writePNGRepresentation(of: m, to: out, format: .L8, colorSpace: CGColorSpaceCreateDeviceGray())
  }
}
