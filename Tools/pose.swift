// Reads contact sheets of video frames and measures the skater's body in each cell with Apple Vision (2D + 3D pose).
// usage: pose out.json sheet.jpg cols rows count t0 dt [sheet cols rows count t0 dt ...]
import Foundation
import Vision
import AppKit
let a = CommandLine.arguments
var out: [[String: Any]] = []
var i = 2
while i + 5 < a.count {
  let path = a[i], cols = Int(a[i+1])!, rows = Double(a[i+2])!, n = Int(a[i+3])!, t0 = Double(a[i+4])!, dt = Double(a[i+5])!
  i += 6
  guard let img = NSImage(contentsOfFile: path), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { print("no image", path); continue }
  let w = Double(cg.width) / Double(cols), h = Double(cg.height) / rows
  for k in 0..<n {
    let r = CGRect(x: Double(k % cols) * w, y: Double(k / cols) * h, width: w, height: h)
    guard let c = cg.cropping(to: r) else { continue }
    // upscale the cell: the detector likes people larger than ~200 px
    let s = max(1.0, 640.0 / w)
    let ctx = CGContext(data: nil, width: Int(w*s), height: Int(h*s), bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
    ctx.interpolationQuality = .high
    ctx.draw(c, in: CGRect(x: 0, y: 0, width: w*s, height: h*s))
    let big = ctx.makeImage()!
    let r2 = VNDetectHumanBodyPoseRequest(), r3 = VNDetectHumanBodyPose3DRequest()
    let hd = VNImageRequestHandler(cgImage: big, options: [:])
    try? hd.perform([r2]); try? hd.perform([r3])
    var row: [String: Any] = ["t": t0 + Double(k) * dt, "sheet": (path as NSString).lastPathComponent, "k": k, "aspect": h / w]
    if let o = r2.results?.max(by: { x, y in
      func ext(_ q: VNHumanBodyPoseObservation) -> Double { let p = (try? q.recognizedPoints(.all))?.values.filter { $0.confidence > 0.2 } ?? []; return (p.map { Double($0.location.y) }.max() ?? 0) - (p.map { Double($0.location.y) }.min() ?? 0) }
      return ext(x) < ext(y) }), let p = try? o.recognizedPoints(.all) {
      var d: [String: [Double]] = [:]
      for (n, q) in p where q.confidence > 0.1 { d[n.rawValue.rawValue] = [Double(q.location.x), Double(q.location.y), Double(q.confidence)] }
      row["p2"] = d
    }
    if let o = r3.results?.first {
      var d: [String: [Double]] = [:]
      for n in o.availableJointNames { if let q = try? o.recognizedPoint(n) { let m = q.position; d[n.rawValue.rawValue] = [Double(m.columns.3.x), Double(m.columns.3.y), Double(m.columns.3.z)] } }
      row["p3"] = d; row["bodyH"] = Double(o.bodyHeight)
      let cam = o.cameraOriginMatrix
      row["cam"] = [cam.columns.0, cam.columns.1, cam.columns.2, cam.columns.3].flatMap { [Double($0.x), Double($0.y), Double($0.z)] }
    }
    out.append(row)
  }
}
let data = try! JSONSerialization.data(withJSONObject: out)
try! data.write(to: URL(fileURLWithPath: a[1]))
print("cells", out.count, "2D", out.filter { $0["p2"] != nil }.count, "3D", out.filter { $0["p3"] != nil }.count)
