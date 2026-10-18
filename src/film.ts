import { z } from 'zod';

// Include this revision in new export identities when renderer behavior changes.
export const filmRenderRevision = 2;
import type { Recipe } from './domain';

export const filmShotSchema = z.object({ renderId: z.string().uuid().optional(), assetId: z.string().uuid().optional(),
  dissolve: z.number().min(0).max(1).optional(),
  framing: z.object({ zoom: z.number().min(1).max(3), endZoom: z.number().min(1).max(3),
    x: z.number().min(0).max(1), y: z.number().min(0).max(1) }).optional(),
  start: z.number().min(0).max(600), end: z.number().positive().max(600) })
  .refine(shot => !!shot.renderId !== !!shot.assetId, 'Choose one take or imported asset.')
  .refine(shot => !shot.renderId || shot.end <= 12, 'A generated take is at most twelve seconds.')
  .refine(shot => shot.end - shot.start >= .25, 'Each shot needs at least a quarter second.');
export const filmTitleSchema = z.object({ id: z.string().uuid(), text: z.string().trim().min(1).max(240),
  start: z.number().min(0).max(600), end: z.number().positive().max(600),
  style: z.enum(['headline', 'caption', 'kicker']), position: z.enum(['top', 'center', 'bottom']),
  animation: z.enum(['fade', 'rise', 'none', 'build', 'typewriter', 'impact', 'wipe']),
  motionDuration: z.number().min(.15).max(4).optional(),
  fontSize: z.number().min(16).max(180).optional(),
  color: z.string().regex(/^#[a-fA-F0-9]{6}$/) })
  .refine(title => title.end - title.start >= .25, 'A title needs at least a quarter second.');
export const filmAudioSchema = z.object({ assetId: z.string().uuid(), start: z.number().min(0).max(600),
  sourceStart: z.number().min(0).max(600), sourceEnd: z.number().positive().max(600), volume: z.number().min(0).max(2) })
  .refine(audio => audio.sourceEnd - audio.sourceStart >= .1, 'An audio clip needs a valid trim.');
export const filmDraftSchema = z.object({
  name: z.string().trim().min(1).max(100), aspect: z.enum(['landscape', 'portrait', 'square']),
  shots: z.array(filmShotSchema).max(48), titles: z.array(filmTitleSchema).max(80).optional(),
  audio: z.array(filmAudioSchema).max(32).optional(), sourceVolume: z.number().min(0).max(1).optional(), normalizeAudio: z.boolean().optional(),
});
export const filmRequestSchema = filmDraftSchema.refine(film => film.shots.length > 0, 'Add footage to your film.')
  .refine(film => film.shots.reduce((sum, shot) => sum + shot.end - shot.start, 0) <= 600, 'Keep films under ten minutes.');
const sha256 = z.string().regex(/^[a-f0-9]{64}$/);
export const filmManifestSchema = filmDraftSchema.safeExtend({ format: z.enum(['aftertake-film/1', 'aftertake-film/2']),
  shots: z.array(filmShotSchema.safeExtend({ sha256 })).min(1).max(48),
  audio: z.array(filmAudioSchema.safeExtend({ sha256 })).max(32).optional() });
export const narrationSchema = z.object({ text: z.string().trim().min(1).max(3000),
  voice: z.enum(['af_heart', 'af_sarah', 'am_michael', 'bm_george']), speed: z.number().min(.8).max(1.3) });
export type FilmAsset = { id: string; name: string; kind: 'video' | 'image' | 'audio'; extension: string; url: string;
  sha256: string; duration: number; width?: number; height?: number; createdAt: string;
  narration?: z.infer<typeof narrationSchema> & { model: string; modelSha256: string; voicesSha256: string; runner: string } };
export type FilmDraft = z.infer<typeof filmDraftSchema>;
// A dissolve overlaps the incoming shot with the outgoing tail. Keep a clean
// half of each shot, even after the user shortens or reorders footage.
export function filmTimeline(shots: { start: number; end: number; dissolve?: number }[]) {
  let cursor = 0, previousCount = 0;
  return shots.map((shot, index) => {
    const count = Math.round(shot.end*24)-Math.round(shot.start*24);
    const overlap = index ? Math.min(Math.round((shot.dissolve || 0)*24), Math.floor(count/2), Math.floor(previousCount/2)) : 0;
    const start = cursor-overlap;
    cursor = start+count; previousCount = count;
    return { start:start/24, end:cursor/24, duration:count/24, overlap:overlap/24 };
  });
}
export type Film = {
  id: string; name: string; state: 'assembling' | 'ready' | 'failed'; createdAt: string;
  requestKey?: string; requestDigest?: string;
  aspect: FilmDraft['aspect']; duration: number; error?: string; output?: string;
  shots: (FilmDraft['shots'][number] & { title: string; sha256: string; recipe?: Recipe; asset?: FilmAsset; workflow?: Record<string, unknown> })[];
  titles?: FilmDraft['titles']; sourceVolume?: number; normalizeAudio?: boolean;
  audio?: (NonNullable<FilmDraft['audio']>[number] & { sha256: string; asset: FilmAsset })[];
};
export const filmGeometry = { landscape: [1280, 720], portrait: [720, 1280], square: [720, 720] } as const;
