import { readFile } from 'node:fs/promises'
import { join } from 'node:path'
import { birds } from '@/components/profile/birds/catalog'

export const dynamic = 'force-static'
export const dynamicParams = false
export function generateStaticParams() {
  return birds.map(({ slug }) => ({ species: slug }))
}
export async function GET(
  _request: Request,
  context: { params: Promise<{ species: string }> },
) {
  const { species } = await context.params
  const bird = birds.find((b) => b.slug === species)
  if (!bird) return new Response(null, { status: 404 })
  const data = await readFile(
    join(
      process.cwd(),
      'assets/tree-birds/avifauna/art',
      bird.slug,
      'detail.glb',
    ),
  )
  return new Response(new Uint8Array(data), {
    headers: {
      'Content-Type': 'model/gltf-binary',
      'Cache-Control': 'public, max-age=86400',
    },
  })
}
