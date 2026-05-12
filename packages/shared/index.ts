import { z } from "zod";

export const OnboardingStart = z.object({
  business_name: z.string().min(2),
  website_url: z.string().url().optional().or(z.literal("")),
  industry: z.string().optional(),
  city: z.string().optional(),
});

export const BrandProfile = z.object({
  id: z.string().uuid(),
  brand_voice: z.string().nullable(),
  target_audience: z.string().nullable(),
  content_pillars: z.array(z.string()).nullable(),
  tone_descriptors: z.array(z.string()).nullable(),
  color_palette: z.array(z.string()).nullable(),
  sample_caption: z.string().nullable(),
  confidence: z.number().nullable(),
});

export const ContentStatus = z.enum([
  "requested", "briefed", "editing", "qa", "awaiting_approval",
  "approved", "scheduled", "published", "revision", "rejected",
]);
export type ContentStatusT = z.infer<typeof ContentStatus>;
