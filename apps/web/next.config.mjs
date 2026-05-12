/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  experimental: { typedRoutes: false },
  images: { remotePatterns: [{ protocol: "http", hostname: "localhost" }] },
};
export default nextConfig;
