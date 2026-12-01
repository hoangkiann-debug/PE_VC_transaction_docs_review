import Foundation
import Vision
import AppKit

let args = Array(CommandLine.arguments.dropFirst())
guard !args.isEmpty else {
    fputs("Usage: ocr_vision.swift image.png [image2.png ...]\n", stderr)
    exit(2)
}

func sortObservations(_ observations: [(VNRectangleObservation, String)]) -> [String] {
    guard observations.count > 1 else {
        return observations.map { $0.1 }
    }
    let leftCol = observations.filter { $0.0.boundingBox.maxX <= 0.48 }
    let rightCol = observations.filter { $0.0.boundingBox.minX >= 0.52 }
    let spanning = observations.filter { $0.0.boundingBox.maxX > 0.48 && $0.0.boundingBox.minX < 0.52 }

    func topToBottom(_ items: [(VNRectangleObservation, String)]) -> [(VNRectangleObservation, String)] {
        return items.sorted { lhs, rhs in
            let avgHeight = max(0.008, (lhs.0.boundingBox.height + rhs.0.boundingBox.height) * 0.35)
            let verticalDelta = lhs.0.boundingBox.midY - rhs.0.boundingBox.midY
            if abs(verticalDelta) > avgHeight {
                return verticalDelta > 0
            }
            return lhs.0.boundingBox.minX < rhs.0.boundingBox.minX
        }
    }

    // Two-column layout heuristic: if >=75% of lines sit cleanly in left/right columns with both populated
    if leftCol.count >= 4 && rightCol.count >= 4 && (leftCol.count + rightCol.count) * 4 >= observations.count * 3 {
        let minColY = min(
            leftCol.map { $0.0.boundingBox.minY }.min() ?? 0.0,
            rightCol.map { $0.0.boundingBox.minY }.min() ?? 0.0
        )
        let maxColY = max(
            leftCol.map { $0.0.boundingBox.maxY }.max() ?? 1.0,
            rightCol.map { $0.0.boundingBox.maxY }.max() ?? 1.0
        )
        let headers = topToBottom(spanning.filter { $0.0.boundingBox.midY > maxColY })
        let middleSpanning = topToBottom(spanning.filter { $0.0.boundingBox.midY <= maxColY && $0.0.boundingBox.midY >= minColY })
        let footers = topToBottom(spanning.filter { $0.0.boundingBox.midY < minColY })
        if middleSpanning.isEmpty {
            return (headers + topToBottom(leftCol) + topToBottom(rightCol) + footers).map { $0.1 }
        }
    }
    return topToBottom(observations).map { $0.1 }
}

func recognizeImage(at path: String) throws -> String {
    guard let image = NSImage(contentsOfFile: path),
          let tiff = image.tiffRepresentation,
          let bitmap = NSBitmapImageRep(data: tiff),
          let cgImage = bitmap.cgImage else {
        throw NSError(domain: "OCRVision", code: 1, userInfo: [NSLocalizedDescriptionKey: "Cannot load image: \(path)"])
    }

    let request = VNRecognizeTextRequest()
    request.recognitionLevel = .accurate
    request.usesLanguageCorrection = true
    if #available(macOS 11.0, *) {
        request.recognitionLanguages = ["zh-Hans", "zh-Hant", "en-US"]
    }

    let handler = VNImageRequestHandler(cgImage: cgImage, options: [:])
    try handler.perform([request])
    let observations = (request.results ?? []).compactMap { observation -> (VNRectangleObservation, String)? in
        guard let text = observation.topCandidates(1).first?.string else { return nil }
        return (observation, text)
    }
    return sortObservations(observations).joined(separator: "\n")
}

if args.count == 1 {
    do {
        let output = try recognizeImage(at: args[0])
        print(output)
    } catch {
        fputs("OCR failed: \(error.localizedDescription)\n", stderr)
        exit(1)
    }
} else {
    var anyFailed = false
    for (idx, path) in args.enumerated() {
        let pageNo = idx + 1
        print("<<<PEVC_PAGE_START:\(pageNo)>>>")
        do {
            let output = try recognizeImage(at: path)
            if !output.isEmpty {
                print(output)
            }
            print("<<<PEVC_PAGE_END:\(pageNo):OK>>>")
        } catch {
            anyFailed = true
            fputs("Page \(pageNo) OCR failed: \(error.localizedDescription)\n", stderr)
            print("<<<PEVC_PAGE_ERROR:\(error.localizedDescription)>>>")
            print("<<<PEVC_PAGE_END:\(pageNo):ERR>>>")
        }
    }
    if anyFailed {
        exit(1)
    }
}
