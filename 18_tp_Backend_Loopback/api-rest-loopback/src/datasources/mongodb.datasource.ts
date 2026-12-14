import '../env';
import {inject, lifeCycleObserver, LifeCycleObserver} from '@loopback/core';
import {juggler} from '@loopback/repository';

const url =
  process.env.MONGODB_URL ??
  process.env.MONGODB_URI ??
  'mongodb://localhost:27017/loopback_tp18';

function resolveDatabaseName(connectionUrl: string): string | undefined {
  if (process.env.MONGODB_DATABASE) {
    return process.env.MONGODB_DATABASE;
  }
  try {
    const parsed = new URL(connectionUrl);
    const dbFromUrl = parsed.pathname.replace(/^\/+/, '');
    return dbFromUrl ? undefined : 'loopback_tp18';
  } catch {
    return undefined;
  }
}

const database = resolveDatabaseName(url);

const config = {
  name: 'mongodb',
  connector: 'mongodb',
  url,
  ...(database ? {database} : {}),
};

// Observe application's life cycle to disconnect the datasource when
// application is stopped. This allows the application to be shut down
// gracefully. The `stop()` method is inherited from `juggler.DataSource`.
// Learn more at https://loopback.io/doc/en/lb4/Life-cycle.html
@lifeCycleObserver('datasource')
export class MongodbDataSource
  extends juggler.DataSource
  implements LifeCycleObserver
{
  static dataSourceName = 'mongodb';
  static readonly defaultConfig = config;

  constructor(
    @inject('datasources.config.mongodb', {optional: true})
    dsConfig: object = config,
  ) {
    super(dsConfig);
  }
}
