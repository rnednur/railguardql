export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
export const API_TIMEOUT = Number(import.meta.env.VITE_API_TIMEOUT) || 30000;
export const APP_NAME = import.meta.env.VITE_APP_NAME || 'RailGuardQL';
export const APP_VERSION = import.meta.env.VITE_APP_VERSION || '1.0.0';

export const STRATEGY_COLORS = {
  schema_first: 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200',
  example_first: 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200',
  rule_first: 'bg-purple-100 text-purple-800 dark:bg-purple-900 dark:text-purple-200',
};

export const STRATEGY_LABELS = {
  schema_first: 'Schema First',
  example_first: 'Example First',
  rule_first: 'Rule First',
};
