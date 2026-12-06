import { headers } from "next/headers";

export async function GET() {
  await headers();
  return Response.json({
    backend_url: process.env.BACKEND_URL || "",
  });
}
