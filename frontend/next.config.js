/** @type {import('next').NextConfig} */
const nextConfig = {
  output: 'standalone',
  
  // API routes configuration
  async rewrites() {
    return {
      beforeFiles: [
        {
          source: '/api/v1/:path*',
          destination: `${process.env.NEXT_PUBLIC_API_URL || 'http://backend:8000/api/v1'}/:path*`,
        },
      ],
    };
  },

  // Environment variables
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1',
  },

  // Image optimization
  images: {
    unoptimized: true,
  },

  // React strict mode
  reactStrictMode: true,

  // Compression
  compress: true,

  // Generate ETags
  generateEtags: true,
};

module.exports = nextConfig;