import { api } from './api';
import { Catalog } from '@/types/api.types';

export const catalogService = {
  async getCatalogs(): Promise<Catalog[]> {
    const response = await api.get<{ catalogs: Catalog[] }>('/api/v1/catalogs');
    return response.data.catalogs;
  },

  async getCatalog(catalogId: string): Promise<Catalog> {
    const response = await api.get<Catalog>(`/api/v1/catalogs/${catalogId}`);
    return response.data;
  },
};
