import { Outlet } from 'react-router-dom';
import { APP_NAME } from '@/config/constants';

export default function Layout() {
  return (
    <div className="min-h-screen bg-background">
      <header className="border-b">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <h1 className="text-2xl font-bold text-primary">{APP_NAME}</h1>
            <div className="text-sm text-muted-foreground">
              Text2SQL ChainPoll Framework
            </div>
          </div>
        </div>
      </header>

      <main className="container mx-auto px-4 py-8">
        <Outlet />
      </main>
    </div>
  );
}
