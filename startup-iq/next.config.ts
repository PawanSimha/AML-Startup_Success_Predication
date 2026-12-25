/**
 * StartupIQ --- AI-powered startup success prediction with explainable intelligence.
 * Copyright (C) 2026 Pawan Simha R
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <https://www.gnu.org/licenses/>.
 */

import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  /* Allow the dev server to serve resources to any origin the browser uses.
     Next.js blocks cross-origin dev-only resources (e.g. /_next/webpack-hmr) by
     default, which silently breaks client-side hydration when the site is opened
     via anything other than localhost — e.g. http://127.0.0.1:3000 or the LAN IP
     (http://192.168.29.136:3000) that `next dev` prints as the "Network" URL.
     Add the LAN IP here if it changes after a network switch. */
  allowedDevOrigins: [
    "localhost",
    "127.0.0.1",
    "192.168.29.136",
  ],
};

export default nextConfig;
