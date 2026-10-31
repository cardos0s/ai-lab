/**
 * Busca negócios no Google Maps (Places API "New" — Text Search) e filtra os que
 * NÃO têm site próprio. Docs: https://developers.google.com/maps/documentation/places/web-service/text-search
 */
import { config, requireConfig } from "../config.js";

export interface Prospect {
  place_id: string;
  business: string;
  phone: string; // 55DDDNUMERO
  category: string | null;
  address: string | null;
  rating: number | null;
  reviews: number | null;
  website: string | null;
}

interface Place {
  id: string;
  displayName?: { text: string };
  formattedAddress?: string;
  internationalPhoneNumber?: string;
  websiteUri?: string;
  rating?: number;
  userRatingCount?: number;
  primaryTypeDisplayName?: { text: string };
  businessStatus?: string;
}

const FIELDS = [
  "places.id",
  "places.displayName",
  "places.formattedAddress",
  "places.internationalPhoneNumber",
  "places.websiteUri",
  "places.rating",
  "places.userRatingCount",
  "places.primaryTypeDisplayName",
  "places.businessStatus",
  "nextPageToken",
].join(",");

// "Site" que na verdade é rede social, agregador de links ou página do Google desativada.
const NOT_A_REAL_SITE =
  /(instagram\.com|facebook\.com|fb\.com|linktr\.ee|linktree|wa\.me|whatsapp\.com|linkedin\.com|tiktok\.com|youtube\.com|business\.site|negocio\.site|bio\.link|beacons\.ai)/i;

export function hasRealWebsite(url?: string | null): boolean {
  return Boolean(url && !NOT_A_REAL_SITE.test(url));
}

/** "+55 11 99876-5432" → "5511998765432". Retorna null se não for número brasileiro. */
export function normalizeBrPhone(raw?: string | null): string | null {
  if (!raw) return null;
  const digits = raw.replace(/\D/g, "");
  if (!digits.startsWith("55") || (digits.length !== 12 && digits.length !== 13)) return null;
  return digits;
}

export const isMobile = (phone: string) => phone.length === 13 && phone[4] === "9";

export async function searchPlaces(query: string, maxPages = 3): Promise<Prospect[]> {
  requireConfig("GOOGLE_PLACES_API_KEY");
  const out: Prospect[] = [];
  let pageToken: string | undefined;

  for (let page = 0; page < maxPages; page++) {
    const res = await fetch("https://places.googleapis.com/v1/places:searchText", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": config.GOOGLE_PLACES_API_KEY,
        "X-Goog-FieldMask": FIELDS,
      },
      body: JSON.stringify({ textQuery: query, languageCode: "pt-BR", regionCode: "BR", pageSize: 20, pageToken }),
    });
    if (!res.ok) throw new Error(`Places API → HTTP ${res.status}: ${await res.text()}`);
    const json = (await res.json()) as { places?: Place[]; nextPageToken?: string };

    for (const p of json.places ?? []) {
      const phone = normalizeBrPhone(p.internationalPhoneNumber);
      if (!phone || (p.businessStatus && p.businessStatus !== "OPERATIONAL")) continue;
      out.push({
        place_id: p.id,
        business: p.displayName?.text ?? "Sem nome",
        phone,
        category: p.primaryTypeDisplayName?.text ?? null,
        address: p.formattedAddress ?? null,
        rating: p.rating ?? null,
        reviews: p.userRatingCount ?? null,
        website: p.websiteUri ?? null,
      });
    }
    pageToken = json.nextPageToken;
    if (!pageToken) break;
  }
  return out;
}
