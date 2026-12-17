/** @type {import('next').NextConfig} */
const nextConfig = {
  // Frame images come from the backend (local) or S3 presigned URLs, so plain <img> is used.
  reactStrictMode: true,
};
export default nextConfig;
