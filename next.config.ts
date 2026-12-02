import type { NextConfig } from 'next';
const nextConfig: NextConfig = {
  async rewrites() {
    return [
      { source: '/draw-your-tree', destination: '/draw-your-tree/index.html' },
    ];
  },
};
export default nextConfig;
