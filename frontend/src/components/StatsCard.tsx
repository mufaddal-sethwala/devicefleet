import { ReactNode } from 'react';
import clsx from 'clsx';

interface StatsCardProps {
  title: string;
  value: string | number;
  icon: ReactNode;
  trend?: {
    value: number;
    label: string;
    positive?: boolean;
  };
  color?: 'default' | 'green' | 'yellow' | 'red' | 'blue';
}

const colorConfig = {
  default: 'bg-gray-700/50 text-gray-400',
  green: 'bg-green-500/20 text-green-400',
  yellow: 'bg-yellow-500/20 text-yellow-400',
  red: 'bg-red-500/20 text-red-400',
  blue: 'bg-blue-500/20 text-blue-400',
};

export default function StatsCard({
  title,
  value,
  icon,
  trend,
  color = 'default',
}: StatsCardProps) {
  return (
    <div className="card">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm font-medium text-gray-400">{title}</p>
          <p className="mt-2 text-3xl font-bold text-white">{value}</p>
          
          {trend && (
            <p
              className={clsx(
                'mt-2 text-sm',
                trend.positive ? 'text-green-400' : 'text-red-400'
              )}
            >
              <span>{trend.positive ? '+' : ''}{trend.value}%</span>
              <span className="text-gray-500 ml-1">{trend.label}</span>
            </p>
          )}
        </div>
        
        <div className={clsx('p-3 rounded-xl', colorConfig[color])}>
          {icon}
        </div>
      </div>
    </div>
  );
}
