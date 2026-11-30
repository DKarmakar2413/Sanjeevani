import { Schema, model } from 'mongoose';

export const REVOKE_REASONS = ['rotated', 'logout', 'reuse-detected'] as const;

const refreshTokenSchema = new Schema(
  {
    user: { type: Schema.Types.ObjectId, ref: 'User', required: true, index: true },
    tokenHash: { type: String, required: true, unique: true },
    expiresAt: { type: Date, required: true },
    revokedAt: { type: Date, default: null },
    revokedReason: { type: String, enum: REVOKE_REASONS, default: null },
    createdByIp: { type: String },
    userAgent: { type: String },
  },
  { timestamps: true },
);

// MongoDB's TTL monitor deletes each token once its expiresAt has passed.
refreshTokenSchema.index({ expiresAt: 1 }, { expireAfterSeconds: 0 });

export const RefreshToken = model('RefreshToken', refreshTokenSchema);
