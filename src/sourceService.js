import { i18n } from "./i18n.js";

export class SourceService {
  constructor() {
    this.books = [];
    this.loaded = false;
  }

  async loadBooks() {
    try {
      const res = await fetch("./data/books_sources.json");
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const json = await res.json();
      this.books = Array.isArray(json) ? json : [];
      this.loaded = true;
    } catch (err) {
      console.warn("[SourceService] Falha ao carregar data/books_sources.json:", err);
      this.books = [];
      this.loaded = false;
    }
  }

  getAllBooks(categoryFilter = "all", searchQuery = "") {
    const q = this.#normalize(searchQuery);
    return this.books.filter(book => {
      if (categoryFilter !== "all" && book.category !== categoryFilter) {
        return false;
      }
      if (!q) return true;
      const hay = this.#normalize(
        [
          book.title,
          book.titleEn,
          book.author,
          book.authorEn,
          book.note,
          book.noteEn,
          book.quote,
          book.quoteEn,
          ...(book.matchKeywords || [])
        ]
          .filter(Boolean)
          .join(" ")
      );
      return hay.includes(q);
    });
  }

  findSourcesForEntity(entity, maxResults = 3) {
    if (!entity || !this.books.length) return [];

    const entityStart = entity.anoInicio ?? -7000;
    const entityEnd = entity.anoFim ?? 1922;
    const entitySlugs = new Set(
      [entity.id, entity.wikiSlug, entity.wikiSlugEn]
        .filter(Boolean)
        .map(s => String(s).trim().toLowerCase())
    );

    const entityText = this.#normalize(
      [
        entity.id,
        entity.nome,
        entity.nomeEn,
        entity.wikiSlug,
        entity.wikiSlugEn,
        entity.nomeAtual,
        entity.nomeAtualEn,
        entity.protagonistas,
        entity.protagonistasEn,
        entity.resumoLocal,
        entity.resumoLocalEn
      ]
        .filter(Boolean)
        .join(" ")
    );

    const entityNameNorm = this.#normalize(
      [entity.nome, entity.nomeEn, entity.wikiSlugEn].filter(Boolean).join(" ")
    );

    const scored = [];

    for (const book of this.books) {
      let score = 0;

      // 1. Direct slug / ID match (highest precision)
      const bookSlugs = (book.matchSlugs || []).map(s => String(s).trim().toLowerCase());
      const hasDirectSlug = bookSlugs.some(s => entitySlugs.has(s));
      if (hasDirectSlug) {
        score += 120;
      }

      // 2. Keyword match against entity name & description
      let kwNameHits = 0;
      let kwTextHits = 0;
      for (const kw of book.matchKeywords || []) {
        const kwNorm = this.#normalize(kw);
        if (!kwNorm || kwNorm.length < 3) continue;
        if (this.#containsWordOrPhrase(entityNameNorm, kwNorm)) {
          kwNameHits += 1;
        } else if (this.#containsWordOrPhrase(entityText, kwNorm)) {
          kwTextHits += 1;
        }
      }
      score += Math.min(kwNameHits, 3) * 32;
      score += Math.min(kwTextHits, 4) * 12;

      // 3. Trade commodity match
      if (
        entity.tipo === "rota_comercial" &&
        entity.recurso &&
        Array.isArray(book.tradeResources) &&
        book.tradeResources.includes(entity.recurso)
      ) {
        score += 38;
      }

      // 4. Chronological overlap
      const [bStart, bEnd] = Array.isArray(book.yearRange) ? book.yearRange : [-7000, 1922];
      const overlapStart = Math.max(entityStart, bStart);
      const overlapEnd = Math.min(entityEnd, bEnd);
      const hasTimeOverlap = overlapStart <= overlapEnd;

      if (hasTimeOverlap) {
        score += 18;
        // Prefer primary sources slightly when era & topic align
        if (book.category === "primary" && (hasDirectSlug || kwNameHits > 0 || kwTextHits > 0)) {
          score += 10;
        }
      } else if (!hasDirectSlug) {
        // Penalize anachronistic matches unless explicitly linked by slug
        const gap = overlapStart - overlapEnd;
        if (gap > 250) {
          score -= 60;
        } else {
          score -= 25;
        }
      }

      // 5. Entity type compatibility
      if (Array.isArray(book.entityTypes) && book.entityTypes.includes(entity.tipo)) {
        score += 4;
      }

      if (score >= 22) {
        scored.push({ book, score });
      }
    }

    // Fallback: if a rare peripheral entity only had weak chronological match, pick best era book
    if (scored.length === 0) {
      for (const book of this.books) {
        const [bStart, bEnd] = Array.isArray(book.yearRange) ? book.yearRange : [-7000, 1922];
        const overlapStart = Math.max(entityStart, bStart);
        const overlapEnd = Math.min(entityEnd, bEnd);
        if (overlapStart <= overlapEnd) {
          const span = Math.max(1, bEnd - bStart);
          // More era-specific works score higher than sweeping multi-millennia surveys
          const specificityBonus = Math.max(0, 20 - Math.log10(span) * 5);
          scored.push({ book, score: 15 + specificityBonus });
        }
      }
    }

    scored.sort((a, b) => b.score - a.score);
    return scored.slice(0, maxResults).map(entry => this.localizeBook(entry.book));
  }

  localizeBook(book) {
    const isEn = i18n.isEnglish();
    return {
      id: book.id,
      category: book.category,
      author: isEn ? (book.authorEn || book.author) : book.author,
      authorDates: isEn ? (book.authorDatesEn || book.authorDates) : book.authorDates,
      title: isEn ? (book.titleEn || book.title) : book.title,
      section: isEn ? (book.sectionEn || book.section) : book.section,
      quote: isEn ? (book.quoteEn || book.quote) : book.quote,
      note: isEn ? (book.noteEn || book.note) : book.note,
      url: isEn ? (book.urlEn || book.urlPt) : (book.urlPt || book.urlEn),
      provider: isEn ? (book.providerEn || book.providerPt) : (book.providerPt || book.providerEn),
      focusYear: book.focusYear,
      focusCoords: book.focusCoords
    };
  }

  #normalize(str) {
    return String(str || "")
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .replace(/_/g, " ")
      .toLowerCase();
  }

  #containsWordOrPhrase(haystack, needle) {
    if (!haystack || !needle) return false;
    const escaped = needle.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    const regex = new RegExp(`(^|[^a-z0-9])${escaped}([^a-z0-9]|$)`);
    return regex.test(haystack);
  }
}
