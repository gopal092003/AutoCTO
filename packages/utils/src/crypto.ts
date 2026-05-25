/* =========================================================
 * AutoCTO Crypto Utilities
 * ========================================================= */

import crypto from "node:crypto";

/* =========================================================
 * Constants
 * ========================================================= */

const DEFAULT_HASH_ALGORITHM =
  "sha256";

const DEFAULT_ENCODING: BufferEncoding =
  "hex";

const UUID_NAMESPACE =
  crypto.randomUUID();

/* =========================================================
 * Hashing
 * ========================================================= */

export const hash = (
  value: string,
  algorithm = DEFAULT_HASH_ALGORITHM,
  encoding: BufferEncoding = DEFAULT_ENCODING
): string => {
  return crypto
    .createHash(algorithm)
    .update(value)
    .digest(encoding);
};

export const sha256 = (
  value: string
): string => {
  return hash(value, "sha256");
};

export const sha512 = (
  value: string
): string => {
  return hash(value, "sha512");
};

export const md5 = (
  value: string
): string => {
  return hash(value, "md5");
};

/* =========================================================
 * HMAC
 * ========================================================= */

export const hmac = (
  value: string,
  secret: string,
  algorithm = "sha256",
  encoding: BufferEncoding = "hex"
): string => {
  return crypto
    .createHmac(
      algorithm,
      secret
    )
    .update(value)
    .digest(encoding);
};

/* =========================================================
 * Random Generators
 * ========================================================= */

export const randomBytes = (
  size = 32
): Buffer => {
  return crypto.randomBytes(size);
};

export const randomHex = (
  size = 32
): string => {
  return crypto
    .randomBytes(size)
    .toString("hex");
};

export const randomBase64 = (
  size = 32
): string => {
  return crypto
    .randomBytes(size)
    .toString("base64");
};

export const generateApiKey = (
  prefix = "acto"
): string => {
  return `${prefix}_${randomHex(
    32
  )}`;
};

export const generateSecret = (
  length = 64
): string => {
  return crypto
    .randomBytes(length)
    .toString("base64url");
};

export const generateUuid =
  (): string => {
    return crypto.randomUUID();
  };

/* =========================================================
 * Token Utilities
 * ========================================================= */

export const generateToken = (
  size = 48
): string => {
  return crypto
    .randomBytes(size)
    .toString("base64url");
};

export const generateNumericCode = (
  length = 6
): string => {
  const min = Math.pow(
    10,
    length - 1
  );

  const max =
    Math.pow(10, length) - 1;

  return crypto
    .randomInt(min, max)
    .toString();
};

/* =========================================================
 * Encryption
 * ========================================================= */

export interface EncryptionResult {
  iv: string;

  encrypted: string;

  authTag: string;
}

export const encrypt = (
  value: string,
  secret: string
): EncryptionResult => {
  const iv =
    crypto.randomBytes(16);

  const key = crypto
    .createHash("sha256")
    .update(secret)
    .digest();

  const cipher =
    crypto.createCipheriv(
      "aes-256-gcm",
      key,
      iv
    );

  const encrypted = Buffer.concat(
    [
      cipher.update(
        value,
        "utf8"
      ),
      cipher.final(),
    ]
  );

  const authTag =
    cipher.getAuthTag();

  return {
    iv: iv.toString("hex"),

    encrypted:
      encrypted.toString("hex"),

    authTag:
      authTag.toString("hex"),
  };
};

export const decrypt = (
  payload: EncryptionResult,
  secret: string
): string => {
  const key = crypto
    .createHash("sha256")
    .update(secret)
    .digest();

  const decipher =
    crypto.createDecipheriv(
      "aes-256-gcm",
      key,
      Buffer.from(
        payload.iv,
        "hex"
      )
    );

  decipher.setAuthTag(
    Buffer.from(
      payload.authTag,
      "hex"
    )
  );

  const decrypted = Buffer.concat(
    [
      decipher.update(
        Buffer.from(
          payload.encrypted,
          "hex"
        )
      ),
      decipher.final(),
    ]
  );

  return decrypted.toString(
    "utf8"
  );
};

/* =========================================================
 * Password Helpers
 * ========================================================= */

export interface PasswordHashResult {
  hash: string;

  salt: string;

  iterations: number;

  keyLength: number;

  digest: string;
}

export const hashPassword = (
  password: string,
  options?: {
    iterations?: number;

    keyLength?: number;

    digest?: string;
  }
): PasswordHashResult => {
  const salt = crypto
    .randomBytes(16)
    .toString("hex");

  const iterations =
    options?.iterations ??
    100000;

  const keyLength =
    options?.keyLength ?? 64;

  const digest =
    options?.digest ?? "sha512";

  const derivedKey =
    crypto.pbkdf2Sync(
      password,
      salt,
      iterations,
      keyLength,
      digest
    );

  return {
    hash: derivedKey.toString(
      "hex"
    ),

    salt,

    iterations,

    keyLength,

    digest,
  };
};

export const verifyPassword = (
  password: string,
  stored: PasswordHashResult
): boolean => {
  const derivedKey =
    crypto.pbkdf2Sync(
      password,
      stored.salt,
      stored.iterations,
      stored.keyLength,
      stored.digest
    );

  const hashBuffer =
    Buffer.from(
      stored.hash,
      "hex"
    );

  return crypto.timingSafeEqual(
    derivedKey,
    hashBuffer
  );
};

/* =========================================================
 * Signatures
 * ========================================================= */

export const signPayload = (
  payload: unknown,
  secret: string
): string => {
  const serialized =
    JSON.stringify(payload);

  return hmac(
    serialized,
    secret
  );
};

export const verifySignature = (
  payload: unknown,
  signature: string,
  secret: string
): boolean => {
  const expected =
    signPayload(
      payload,
      secret
    );

  return crypto.timingSafeEqual(
    Buffer.from(signature),
    Buffer.from(expected)
  );
};

/* =========================================================
 * Checksums
 * ========================================================= */

export const checksum = (
  value: string | Buffer
): string => {
  return crypto
    .createHash("sha256")
    .update(value)
    .digest("hex");
};

export const fileChecksum = async (
  buffer: Buffer
): Promise<string> => {
  return checksum(buffer);
};

/* =========================================================
 * Safe Comparison
 * ========================================================= */

export const safeEqual = (
  a: string,
  b: string
): boolean => {
  const aBuffer =
    Buffer.from(a);

  const bBuffer =
    Buffer.from(b);

  if (
    aBuffer.length !==
    bBuffer.length
  ) {
    return false;
  }

  return crypto.timingSafeEqual(
    aBuffer,
    bBuffer
  );
};

/* =========================================================
 * UUID Helpers
 * ========================================================= */

export const deterministicUuid = (
  value: string
): string => {
  return crypto
    .createHash("sha256")
    .update(
      `${UUID_NAMESPACE}:${value}`
    )
    .digest("hex")
    .slice(0, 32);
};

/* =========================================================
 * PEM Helpers
 * ========================================================= */

export const generateRsaKeyPair =
  (): {
    publicKey: string;

    privateKey: string;
  } => {
    const {
      publicKey,
      privateKey,
    } = crypto.generateKeyPairSync(
      "rsa",
      {
        modulusLength: 4096,

        publicKeyEncoding: {
          type: "spki",

          format: "pem",
        },

        privateKeyEncoding: {
          type: "pkcs8",

          format: "pem",
        },
      }
    );

    return {
      publicKey,

      privateKey,
    };
  };