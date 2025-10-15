import { api } from './api';
import { GenerateSqlRequest, PollRound, SubmitFeedbackRequest } from '@/types/api.types';

export const chainpollService = {
  async generateSql(data: GenerateSqlRequest): Promise<PollRound> {
    const response = await api.post<PollRound>('/api/v1/chainpoll/generate', data);
    return response.data;
  },

  async getPoll(pollId: string): Promise<PollRound> {
    const response = await api.get<PollRound>(`/api/v1/chainpoll/${pollId}`);
    return response.data;
  },

  async submitFeedback(pollId: string, data: SubmitFeedbackRequest) {
    const response = await api.post(`/api/v1/chainpoll/${pollId}/feedback`, data);
    return response.data;
  },
};
