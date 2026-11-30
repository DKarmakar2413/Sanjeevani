import mongoose from 'mongoose';
import { logger } from './logger.js';

// Drop query filter fields that are not in the schema.
mongoose.set('strictQuery', true);

export async function connectDb(uri: string): Promise<void> {
  await mongoose.connect(uri);
  // Never log the URI: it can contain credentials.
  logger.info({ db: mongoose.connection.name }, 'Connected to MongoDB');
}

export async function disconnectDb(): Promise<void> {
  await mongoose.disconnect();
}

export function isDbConnected(): boolean {
  return mongoose.connection.readyState === mongoose.ConnectionStates.connected;
}
