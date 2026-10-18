import { z } from 'zod';
import type { Clip } from './domain';

export const imageRequestSchema = z.object({
  format: z.literal('aftertake-image/1'), name: z.string().trim().min(1).max(100),
  prompt: z.string().trim().min(5).max(2000), seed: z.number().int().min(0).max(2 ** 32 - 1),
  aspect: z.enum(['square', 'landscape', 'portrait']),
  style: z.enum(['none', 'cinematic', 'photo', 'illustration', 'product', 'anime']),
});
export type ImageRequest = z.infer<typeof imageRequestSchema>;
export type ImageGeneration = { id: string; request: ImageRequest; state: string; progress: number | null;
  requestKey?:string;requestDigest?:string;
  createdAt: string; updatedAt: string; jobId?: string; stage?: string; error?: string;
  workflow: Record<string, unknown>; clip?: Clip };
export const imageTerminal = new Set(['succeeded', 'failed', 'canceled', 'expired', 'output_error']);
export const imageBusy = (image: ImageGeneration) => !imageTerminal.has(image.state);
export const imageDimensions = (aspect: ImageRequest['aspect']) => ({ square: [1024, 1024], landscape: [1152, 768], portrait: [768, 1152] } as const)[aspect];
const styles: Record<ImageRequest['style'], string> = {
  none: '', cinematic: 'Cinematic composition, dramatic motivated lighting, carefully graded color and fine film texture.',
  photo: 'Photographic image, natural material detail, believable lighting and coherent perspective.',
  illustration: 'Expressive hand-drawn illustration with carefully composed shapes, color and linework.',
  product: 'Premium product photograph with controlled studio lighting, crisp material detail and a clean composition.',
  anime: 'Detailed anime illustration with expressive clean linework, cel shading and a cohesive color palette.',
};
export function imagePrompt(request: ImageRequest) { return [request.prompt.trim(), styles[request.style]].filter(Boolean).join('\n\n'); }
