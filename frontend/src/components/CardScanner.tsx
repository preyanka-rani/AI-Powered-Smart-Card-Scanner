'use client'

import { useState, useRef, useEffect } from 'react'
import axios from 'axios'

interface Location {
  latitude: number | null
  longitude: number | null
}

interface ScanResult {
  card_type: string
  extracted_data: Record<string, any>
  vcf_download_url: string
  scan_time: string
  location: Location
}

export default function CardScanner() {
  const [stream, setStream] = useState<MediaStream | null>(null)
  const [capturedImage, setCapturedImage] = useState<string | null>(null)
  const [scanning, setScanning] = useState(false)
  const [result, setResult] = useState<ScanResult | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [location, setLocation] = useState<Location>({ latitude: null, longitude: null })
  
  const videoRef = useRef<HTMLVideoElement>(null)
  const canvasRef = useRef<HTMLCanvasElement>(null)

  const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8082'

  // Get GPS location on component mount
  useEffect(() => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          setLocation({
            latitude: position.coords.latitude,
            longitude: position.coords.longitude,
          })
        },
        (error) => {
          console.warn('GPS error:', error)
          // Continue without location
        }
      )
    }
  }, [])

  // Start camera stream
  const startCamera = async () => {
    try {
      const mediaStream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: 'environment', width: 1280, height: 720 },
      })
      setStream(mediaStream)
      if (videoRef.current) {
        videoRef.current.srcObject = mediaStream
      }
      setError(null)
    } catch (err) {
      setError('Failed to access camera. Please grant camera permission.')
      console.error('Camera error:', err)
    }
  }

  // Stop camera stream
  const stopCamera = () => {
    if (stream) {
      stream.getTracks().forEach((track) => track.stop())
      setStream(null)
    }
  }

  // Capture image from video
  const captureImage = () => {
    if (videoRef.current && canvasRef.current) {
      const video = videoRef.current
      const canvas = canvasRef.current
      const context = canvas.getContext('2d')

      canvas.width = video.videoWidth
      canvas.height = video.videoHeight

      if (context) {
        context.drawImage(video, 0, 0, canvas.width, canvas.height)
        const imageData = canvas.toDataURL('image/jpeg', 0.8)
        setCapturedImage(imageData)
        stopCamera()
      }
    }
  }

  // Retake image
  const retakeImage = () => {
    setCapturedImage(null)
    setResult(null)
    setError(null)
    startCamera()
  }

  // Submit image to backend
  const submitImage = async () => {
    if (!capturedImage) return

    setScanning(true)
    setError(null)

    try {
      // Convert base64 to blob
      const blob = await fetch(capturedImage).then((res) => res.blob())
      
      // Create FormData
      const formData = new FormData()
      formData.append('file', blob, 'card.jpg')
      
      if (location.latitude !== null) {
        formData.append('latitude', location.latitude.toString())
      }
      if (location.longitude !== null) {
        formData.append('longitude', location.longitude.toString())
      }

      // Send to backend
      const response = await axios.post<ScanResult>(`${API_URL}/scan-card`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })

      setResult(response.data)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to process card. Please try again.')
      console.error('Scan error:', err)
    } finally {
      setScanning(false)
    }
  }

  // Download VCF file
  const downloadVCF = () => {
    if (result?.vcf_download_url) {
      window.open(`${API_URL}${result.vcf_download_url}`, '_blank')
    }
  }

  return (
    <div className="bg-white rounded-lg shadow-xl p-6">
      {/* Error Display */}
      {error && (
        <div className="mb-4 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
          {error}
        </div>
      )}

      {/* Camera View or Captured Image */}
      <div className="mb-6">
        <div className="relative bg-gray-900 rounded-lg overflow-hidden aspect-video">
          {!capturedImage ? (
            <>
              <video
                ref={videoRef}
                autoPlay
                playsInline
                className="w-full h-full object-cover"
              />
              {!stream && (
                <div className="absolute inset-0 flex items-center justify-center">
                  <button
                    onClick={startCamera}
                    className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
                  >
                    Start Camera
                  </button>
                </div>
              )}
            </>
          ) : (
            <img
              src={capturedImage}
              alt="Captured card"
              className="w-full h-full object-contain"
            />
          )}
          <canvas ref={canvasRef} className="hidden" />
        </div>
      </div>

      {/* Action Buttons */}
      <div className="flex gap-3 mb-6">
        {stream && !capturedImage && (
          <>
            <button
              onClick={captureImage}
              className="flex-1 px-6 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 transition font-medium"
            >
              📸 Capture Image
            </button>
            <button
              onClick={stopCamera}
              className="px-6 py-3 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition"
            >
              Cancel
            </button>
          </>
        )}

        {capturedImage && !result && (
          <>
            <button
              onClick={submitImage}
              disabled={scanning}
              className="flex-1 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition font-medium disabled:bg-blue-400"
            >
              {scanning ? '🔄 Processing...' : '✨ Scan Card'}
            </button>
            <button
              onClick={retakeImage}
              className="px-6 py-3 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition"
            >
              Retake
            </button>
          </>
        )}

        {result && (
          <button
            onClick={retakeImage}
            className="flex-1 px-6 py-3 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition font-medium"
          >
            Scan Another Card
          </button>
        )}
      </div>

      {/* GPS Location Display */}
      {location.latitude && (
        <div className="mb-4 text-sm text-gray-600">
          📍 Location: {location.latitude.toFixed(6)}, {location.longitude?.toFixed(6)}
        </div>
      )}

      {/* Results Display */}
      {result && (
        <div className="space-y-4">
          <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
            <h3 className="font-bold text-green-800 mb-2">✅ Card Scanned Successfully</h3>
            <p className="text-gray-700">
              <strong>Card Type:</strong> {result.card_type}
            </p>
            <p className="text-sm text-gray-600">
              Scanned at: {new Date(result.scan_time).toLocaleString()}
            </p>
          </div>

          {/* Extracted Data */}
          <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
            <h3 className="font-bold text-blue-800 mb-3">📋 Extracted Information</h3>
            <div className="space-y-2">
              {Object.entries(result.extracted_data).map(([key, value]) => (
                <div key={key} className="flex">
                  <span className="font-medium text-gray-700 capitalize w-32">
                    {key.replace('_', ' ')}:
                  </span>
                  <span className="text-gray-900">{value || 'N/A'}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Download VCF Button */}
          {result.vcf_download_url && (
            <button
              onClick={downloadVCF}
              className="w-full px-6 py-3 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition font-medium"
            >
              📥 Download VCF Contact File
            </button>
          )}
        </div>
      )}
    </div>
  )
}
