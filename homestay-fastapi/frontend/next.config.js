/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  // The app uses plain <img>, so keep the unused image optimizer switched off.
  images: { unoptimized: true },
};
module.exports = nextConfig;
