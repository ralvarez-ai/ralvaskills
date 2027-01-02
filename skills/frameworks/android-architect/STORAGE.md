# Android Storage, Secrets & Offline Cache

Extracted from [SKILL.md §4](SKILL.md#4-secrets-and-local-storage). Pinned versions in [STACK.md](STACK.md).

## 1. Encryption and Keystore

- **Never use deprecated `androidx.security:security-crypto` (`EncryptedSharedPreferences`, `MasterKeys`).** Google deprecated it through `1.1.0` due to OEM keyset corruption and main-thread I/O. Use **direct Android Keystore AES-GCM** (via a single shared helper like `KeystoreCipher`, never copy-pasted across stores) or **DataStore + Google Tink** for token persistence.
- **Direct Keystore AES-GCM rules:** let Keystore generate a fresh 12-byte IV (`setRandomizedEncryptionRequired(true)`, never a caller-supplied or static IV), store the IV beside the ciphertext, and catch `KeyPermanentlyInvalidatedException` / `AEADBadTagException` to fail closed (delete the corrupted blob and key, clear session, and force re-authentication).
- **Preferences:** use DataStore for key-value preferences; keep `SharedPreferences` behind an edge storage interface.

## 2. Room and SQLCipher

- **Encrypt sensitive Room databases with `net.zetetic:sqlcipher-android`.** Android File-Based Encryption only protects while locked or powered off; once unlocked, rooted devices and ADB pulls read plaintext SQLite. Never use the abandoned `net.zetetic:android-database-sqlcipher` artifact; `sqlcipher-android` `4.6.1+` ships 16KB page-aligned native libraries required by Google Play.
- **Key handling:** generate a random 32-byte key with `SecureRandom`, wrap it with Android Keystore AES-GCM, and initialize Room/SQLCipher through a **lazy suspending factory** on `Dispatchers.IO` (never `runBlocking` inside a DI `single {}`). Pass `key.copyOf()` to `SupportOpenHelperFactory` inside `try { ... } finally { key.fill(0) }`. Zero the **caller's original unwrapped `key`** immediately, **never** the `copyOf()` array handed to `SupportOpenHelperFactory`: Room opens the DB lazily and the factory holds that `byte[]` by reference (clearing it on first open when `clearPassphrase = true`). Construct a new factory if reopening the DB after close.
- **ProGuard / native load:** keep SQLCipher rules in `:core:database/consumer-rules.pro` (`net.zetetic.database.sqlcipher.**`) and call `System.loadLibrary("sqlcipher")` before building Room.
- **Exported schemas:** always set `exportSchema = true` on Room with `ksp { arg("room.schemaLocation", "$projectDir/schemas") }` and commit the exported JSON schemas so future migrations stay testable.

## 3. Backups, manifest safety, and recents

- **Manifest audit checklist (all five required):**
  1. `android:allowBackup="false"`
  2. `android:dataExtractionRules="@xml/data_extraction_rules"` (exclude both `<cloud-backup>` and `<device-transfer>` on API 31+)
  3. `android:fullBackupContent="@xml/backup_rules"` (for API 24-30)
  4. `android:enableOnBackInvokedCallback="true"`
  5. `android:usesCleartextTraffic="false"`
- **Why extraction rules matter:** `allowBackup="false"` does **not** block device-to-device (D2D) transfers on API 31+. Missing rules let D2D copy Keystore-wrapped blobs without the hardware key and crash-loop on launch.
- **Recents suppression:** set `setRecentsScreenshotEnabled(false)` on API 33+ and `FLAG_SECURE` below API 33 or while locked. To support debug screenshot/inspector workflows without weakening release builds, gate runtime `FLAG_SECURE` with `BuildConfig.BLOCK_SCREENSHOTS` (`false` in `debug`, `true` in `release`, overridable via a Gradle property or env var) while keeping API 33+ `setRecentsScreenshotEnabled(false)` always enabled and `FLAG_SECURE` always enforced when locked or on `< API 33`.
- **Sign-out hygiene:** clear both session credentials and the local DB cache on sign-out.

## 4. Offline caching and outbox decision matrix

| Concern | Default (companion apps, modest rows) | Promote when |
|---|---|---|
| Read storage | Snapshot table `(profileId, bucket, cacheKey, payloadJson, fetchedAtEpochMs, etag)` | Normalized Room entity tables + reactive `Flow` when ledgers exceed ~10k rows or require offline SQL search/joins/aggregates |
| Paging | Cached page blobs + cursor keys | Paging 3 + `RemoteMediator` when lists scroll deeply offline |
| Encryption | **SQLCipher + Keystore** for financial, PII, health, or private data | Plain Room only for non-sensitive data (public catalogs, workouts) |
| Freshness & bounds | Store `etag`/`data_version`, enforce **TTL + byte cap** (prune oldest by `fetchedAtEpochMs`, e.g. 7d / 20 MB) | Event-driven invalidation / delta sync endpoints |
| Writes offline | Relational `outbox_ops` table + `WorkManager` (`NetworkType.CONNECTED`), `Idempotency-Key`, weak-ETag `If-Match`, sign-out guard, and conflict review sheet | Same contract; keep outbox separate from cache so pruning never drops unsent user writes |
| Migrations | `exportSchema = true`, explicit `Migration(from, to)`, and **tested migrations** (`MigrationTestHelper` / host test; never leave `commonTest` unattached) | Auto-migrations only for trivial additive changes with committed schema JSON |

## 5. Cache write safety

- Never overwrite a healthy persisted snapshot when a multi-endpoint enrichment fetch partially fails; merge or skip the write and keep the previous snapshot.
- Wrap persisted JSON decoding in `runCatching` so schema evolution never crashes startup.
- Use one unified offline/outbox status banner (for example `Offline · synced 4m ago`, `2 pending · Tap to review`) and one outbox review sheet shared across screens.
