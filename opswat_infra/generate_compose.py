import yaml

services = {}
networks = {'ieap-network': {'driver': 'bridge'}}

# 1. Ministack
services['ministack'] = {
    'image': 'ministackorg/ministack:latest',
    'container_name': 'ministack',
    'ports': ['4566:4566'],
    'environment': ['SERVICES=s3,ssm,iam', 'DEBUG=1', 'DOCKER_HOST=unix:///var/run/docker.sock'],
    'volumes': ['/var/run/docker.sock:/var/run/docker.sock'],
    'networks': ['ieap-network'],
    'deploy': {'resources': {'limits': {'memory': '256M'}}},
    'healthcheck': {'test': ["CMD", "curl", "-f", "http://localhost:4566/_localstack/health"], 'interval': '10s', 'timeout': '5s', 'retries': 5}
}

# 2. Database (PostgreSQL)
services['db'] = {
    'image': 'postgres:15-alpine',
    'container_name': 'ieap_db',
    'environment': ['POSTGRES_USER=ieap', 'POSTGRES_PASSWORD=ieap', 'POSTGRES_DB=ieap'],
    'networks': ['ieap-network'],
    'deploy': {'resources': {'limits': {'memory': '128M'}}},
    'healthcheck': {'test': ["CMD-SHELL", "pg_isready -U ieap"], 'interval': '10s', 'timeout': '5s', 'retries': 5}
}

# 3. Redis (Cache)
services['redis'] = {
    'image': 'redis:7-alpine',
    'container_name': 'ieap_redis',
    'networks': ['ieap-network'],
    'deploy': {'resources': {'limits': {'memory': '64M'}}},
    'healthcheck': {'test': ["CMD", "redis-cli", "ping"], 'interval': '10s', 'timeout': '5s', 'retries': 5}
}

# 4. OAuth2-Proxy
services['oauth2-proxy'] = {
    'image': 'quay.io/oauth2-proxy/oauth2-proxy:v7.4.0',
    'container_name': 'oauth2_proxy',
    'command': [
        '--provider=azure', '--client-id=${AZURE_CLIENT_ID}', '--client-secret=${AZURE_CLIENT_SECRET}',
        '--azure-tenant=${AZURE_TENANT_ID}', '--email-domain=*', '--upstream=http://api-core:8000',
        '--http-address=0.0.0.0:4180', '--cookie-secret=OAUTH2_PROXY_COOKIE_SECRET_32_BYTES_'
    ],
    'networks': ['ieap-network'],
    'deploy': {'resources': {'limits': {'memory': '64M'}}}
}

# Generate 5 APIs, 5 Workers, 5 Frontends
for i in range(1, 6):
    services[f'api-{i}'] = {
        'build': './services/api',
        'container_name': f'ieap_api_{i}',
        'environment': ['AWS_ENDPOINT_URL=http://ministack:4566'],
        'networks': ['ieap-network'],
        'deploy': {'resources': {'limits': {'memory': '64M'}}},
        'depends_on': {
            'db': {'condition': 'service_healthy'},
            'redis': {'condition': 'service_healthy'},
            'ministack': {'condition': 'service_healthy'}
        },
        'healthcheck': {'test': ["CMD", "curl", "-f", "http://localhost:8000/health"], 'interval': '15s', 'timeout': '5s', 'retries': 3}
    }
    
    services[f'worker-{i}'] = {
        'build': './services/worker',
        'container_name': f'ieap_worker_{i}',
        'environment': ['WORKER_ID='+str(i)],
        'networks': ['ieap-network'],
        'deploy': {'resources': {'limits': {'memory': '64M'}}},
        'depends_on': {
            'db': {'condition': 'service_healthy'},
            'redis': {'condition': 'service_healthy'}
        }
    }
    
    services[f'frontend-{i}'] = {
        'build': './services/frontend',
        'container_name': f'ieap_frontend_{i}',
        'networks': ['ieap-network'],
        'deploy': {'resources': {'limits': {'memory': '32M'}}}
    }

# 20. Nginx
services['nginx'] = {
    'image': 'nginx:alpine',
    'container_name': 'nginx_proxy',
    'volumes': ['./nginx/nginx.conf:/etc/nginx/nginx.conf:ro'],
    'ports': ['80:80'],
    'networks': ['ieap-network'],
    'deploy': {'resources': {'limits': {'memory': '64M'}}},
    'depends_on': {
        'oauth2-proxy': {'condition': 'service_started'},
        'api-1': {'condition': 'service_healthy'}
    }
}

compose = {
    'version': '3.8',
    'services': services,
    'networks': networks
}

with open('docker-compose.yml', 'w') as f:
    yaml.dump(compose, f, sort_keys=False)
