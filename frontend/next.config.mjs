/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8001',
  },
  // Disable source maps in production to avoid 404 errors
  productionBrowserSourceMaps: false,
  // Optimize font loading
  optimizeFonts: true,
}

export default nextConfig
