/* =========================================================
 * AutoCTO Pagination Utilities
 * ========================================================= */

export interface PaginationParams {
  page?: number;

  limit?: number;
}

export interface CursorPaginationParams {
  cursor?: string;

  limit?: number;
}

export interface PaginationMeta {
  page: number;

  limit: number;

  total: number;

  totalPages: number;

  hasNextPage: boolean;

  hasPreviousPage: boolean;
}

export interface CursorPaginationMeta {
  limit: number;

  nextCursor?: string;

  previousCursor?: string;

  hasNextPage: boolean;

  hasPreviousPage: boolean;
}

export interface PaginatedResult<T> {
  items: T[];

  pagination: PaginationMeta;
}

export interface CursorPaginatedResult<T> {
  items: T[];

  pagination: CursorPaginationMeta;
}

/* =========================================================
 * Constants
 * ========================================================= */

export const DEFAULT_PAGE = 1;

export const DEFAULT_LIMIT = 20;

export const MAX_LIMIT = 100;

/* =========================================================
 * Normalization
 * ========================================================= */

export const normalizePage = (
  page?: number
): number => {
  if (
    !page ||
    Number.isNaN(page)
  ) {
    return DEFAULT_PAGE;
  }

  return Math.max(
    1,
    Math.floor(page)
  );
};

export const normalizeLimit = (
  limit?: number
): number => {
  if (
    !limit ||
    Number.isNaN(limit)
  ) {
    return DEFAULT_LIMIT;
  }

  return Math.min(
    MAX_LIMIT,
    Math.max(
      1,
      Math.floor(limit)
    )
  );
};

/* =========================================================
 * Offset Calculations
 * ========================================================= */

export const calculateOffset = (
  page = DEFAULT_PAGE,
  limit = DEFAULT_LIMIT
): number => {
  const normalizedPage =
    normalizePage(page);

  const normalizedLimit =
    normalizeLimit(limit);

  return (
    (normalizedPage - 1) *
    normalizedLimit
  );
};

export const calculateTotalPages = (
  total: number,
  limit: number
): number => {
  if (total <= 0) {
    return 0;
  }

  return Math.ceil(
    total / limit
  );
};

/* =========================================================
 * Metadata Builders
 * ========================================================= */

export const buildPaginationMeta = (
  total: number,
  params: PaginationParams = {}
): PaginationMeta => {
  const page =
    normalizePage(
      params.page
    );

  const limit =
    normalizeLimit(
      params.limit
    );

  const totalPages =
    calculateTotalPages(
      total,
      limit
    );

  return {
    page,

    limit,

    total,

    totalPages,

    hasNextPage:
      page < totalPages,

    hasPreviousPage:
      page > 1,
  };
};

export const buildCursorPaginationMeta =
  (
    options: {
      limit: number;

      nextCursor?: string;

      previousCursor?: string;
    }
  ): CursorPaginationMeta => {
    return {
      limit:
        normalizeLimit(
          options.limit
        ),

      nextCursor:
        options.nextCursor,

      previousCursor:
        options.previousCursor,

      hasNextPage:
        Boolean(
          options.nextCursor
        ),

      hasPreviousPage:
        Boolean(
          options.previousCursor
        ),
    };
  };

/* =========================================================
 * Pagination Wrappers
 * ========================================================= */

export const paginate = <
  T
>(
  items: T[],
  total: number,
  params: PaginationParams = {}
): PaginatedResult<T> => {
  return {
    items,

    pagination:
      buildPaginationMeta(
        total,
        params
      ),
  };
};

export const paginateCursor = <
  T
>(
  items: T[],
  options: {
    limit: number;

    nextCursor?: string;

    previousCursor?: string;
  }
): CursorPaginatedResult<T> => {
  return {
    items,

    pagination:
      buildCursorPaginationMeta(
        options
      ),
  };
};

/* =========================================================
 * Array Pagination
 * ========================================================= */

export const paginateArray = <
  T
>(
  items: T[],
  params: PaginationParams = {}
): PaginatedResult<T> => {
  const page =
    normalizePage(
      params.page
    );

  const limit =
    normalizeLimit(
      params.limit
    );

  const offset =
    calculateOffset(
      page,
      limit
    );

  const paginatedItems =
    items.slice(
      offset,
      offset + limit
    );

  return paginate(
    paginatedItems,
    items.length,
    {
      page,
      limit,
    }
  );
};

/* =========================================================
 * Cursor Encoding
 * ========================================================= */

export const encodeCursor = (
  value: string
): string => {
  return Buffer.from(
    value
  ).toString("base64url");
};

export const decodeCursor = (
  cursor: string
): string => {
  return Buffer.from(
    cursor,
    "base64url"
  ).toString("utf8");
};

/* =========================================================
 * Cursor Helpers
 * ========================================================= */

export const createNextCursor = <
  T extends {
    id?: string;
  }
>(
  items: T[]
): string | undefined => {
  if (
    items.length === 0
  ) {
    return undefined;
  }

  const lastItem =
    items[
      items.length - 1
    ];

  if (!lastItem?.id) {
    return undefined;
  }

  return encodeCursor(
    lastItem.id
  );
};

export const createPreviousCursor =
  <
    T extends {
      id?: string;
    }
  >(
    items: T[]
  ): string | undefined => {
    if (
      items.length === 0
    ) {
      return undefined;
    }

    const firstItem =
      items[0];

    if (
      !firstItem?.id
    ) {
      return undefined;
    }

    return encodeCursor(
      firstItem.id
    );
  };

/* =========================================================
 * Validation
 * ========================================================= */

export const isValidPaginationParams =
  (
    params: PaginationParams
  ): boolean => {
    const page =
      params.page;

    const limit =
      params.limit;

    if (
      page !== undefined &&
      (!Number.isInteger(
        page
      ) ||
        page < 1)
    ) {
      return false;
    }

    if (
      limit !== undefined &&
      (!Number.isInteger(
        limit
      ) ||
        limit < 1 ||
        limit > MAX_LIMIT)
    ) {
      return false;
    }

    return true;
  };

/* =========================================================
 * Database Helpers
 * ========================================================= */

export interface DatabasePagination {
  skip: number;

  take: number;
}

export const toDatabasePagination =
  (
    params: PaginationParams = {}
  ): DatabasePagination => {
    const page =
      normalizePage(
        params.page
      );

    const limit =
      normalizeLimit(
        params.limit
      );

    return {
      skip:
        calculateOffset(
          page,
          limit
        ),

      take: limit,
    };
  };

/* =========================================================
 * Infinite Scroll Helpers
 * ========================================================= */

export const hasReachedEnd = (
  currentPage: number,
  totalPages: number
): boolean => {
  return (
    currentPage >=
    totalPages
  );
};

export const nextPage = (
  currentPage: number
): number => {
  return (
    normalizePage(
      currentPage
    ) + 1
  );
};