// Jenkins declarative pipeline (no GitHub Actions, no Vercel/Firebase).
pipeline {
  agent any
  parameters {
    choice(name: 'DEPLOY_MODE', choices: ['public', 'private', 'hybrid'],
           description: 'public = cloud providers, private = on-prem hypervisors, hybrid = both')
    booleanParam(name: 'AWS_EC2_LAMBDA', defaultValue: false, description: 'Public: AWS EC2 + Lambda')
    booleanParam(name: 'AZURE',  defaultValue: false, description: 'Public: Azure VM')
    booleanParam(name: 'GCP',    defaultValue: false, description: 'Public: GCP Compute Engine')
    booleanParam(name: 'ORACLE', defaultValue: false, description: 'Public: Oracle Cloud')
    string(name: 'HYPERVISORS', defaultValue: 'virtualbox',
           description: 'Private: comma list, e.g. virtualbox,libvirt,hyperv,vmware_desktop')
    booleanParam(name: 'DEPLOY_K8S', defaultValue: false, description: 'Also deploy to a Kubernetes cluster')
    text(name: 'FIREWALL_YAML', defaultValue: '',
         description: 'Optional: paste a full replacement for config/firewall.yaml')
    string(name: 'REGISTRY', defaultValue: 'docker.io/YOURUSER', description: 'Container registry path')
    booleanParam(name: 'DESTROY', defaultValue: false, description: 'Tear down instead of deploy')
  }
  environment {
    IMAGE = "${params.REGISTRY}/hybrid-app:${env.BUILD_NUMBER}"
  }
  stages {
    stage('Firewall') {
      steps {
        script {
          if (params.FIREWALL_YAML?.trim()) { writeFile file: 'config/firewall.yaml', text: params.FIREWALL_YAML }
        }
        sh 'python3 scripts/firewall.py validate && python3 scripts/firewall.py list'
      }
    }
    stage('Build & push image') {
      when { expression { !params.DESTROY } }
      steps {
        withCredentials([usernamePassword(credentialsId: 'registry-creds', usernameVariable: 'RU', passwordVariable: 'RP')]) {
          sh '''
            docker build -t "$IMAGE" .
            echo "$RP" | docker login -u "$RU" --password-stdin "${REGISTRY%%/*}"
            docker push "$IMAGE"
          '''
        }
      }
    }
    stage('Public cloud') {
      when { expression { params.DEPLOY_MODE in ['public', 'hybrid'] } }
      parallel {
        stage('AWS') {
          when { expression { params.AWS_EC2_LAMBDA } }
          steps {
            withCredentials([usernamePassword(credentialsId: 'aws-creds', usernameVariable: 'AWS_ACCESS_KEY_ID', passwordVariable: 'AWS_SECRET_ACCESS_KEY')]) {
              sh 'TF_VAR_image="$IMAGE" scripts/deploy_cloud.sh aws ' + (params.DESTROY ? 'destroy' : 'apply')
            }
          }
        }
        stage('Azure') {
          when { expression { params.AZURE } }
          steps {
            withCredentials([string(credentialsId: 'azure-sp-json', variable: 'AZ_JSON'), string(credentialsId: 'ssh-public-key', variable: 'SSHPUB')]) {
              sh '''
                export ARM_CLIENT_ID=$(echo "$AZ_JSON" | jq -r .clientId) ARM_CLIENT_SECRET=$(echo "$AZ_JSON" | jq -r .clientSecret) \
                       ARM_TENANT_ID=$(echo "$AZ_JSON" | jq -r .tenantId) ARM_SUBSCRIPTION_ID=$(echo "$AZ_JSON" | jq -r .subscriptionId)
                TF_VAR_image="$IMAGE" TF_VAR_ssh_public_key="$SSHPUB" scripts/deploy_cloud.sh azure ''' + (params.DESTROY ? 'destroy' : 'apply')
            }
          }
        }
        stage('GCP') {
          when { expression { params.GCP } }
          steps {
            withCredentials([file(credentialsId: 'gcp-sa-key', variable: 'GOOGLE_APPLICATION_CREDENTIALS'), string(credentialsId: 'gcp-project', variable: 'TF_VAR_project')]) {
              sh 'TF_VAR_image="$IMAGE" scripts/deploy_cloud.sh gcp ' + (params.DESTROY ? 'destroy' : 'apply')
            }
          }
        }
        stage('Oracle') {
          when { expression { params.ORACLE } }
          steps {
            withCredentials([file(credentialsId: 'oci-config', variable: 'OCI_CONFIG'), file(credentialsId: 'oci-key', variable: 'OCI_KEY'), string(credentialsId: 'oci-compartment', variable: 'TF_VAR_compartment_id'), string(credentialsId: 'ssh-public-key', variable: 'SSHPUB')]) {
              sh '''
                mkdir -p ~/.oci && cp "$OCI_CONFIG" ~/.oci/config && cp "$OCI_KEY" ~/.oci/oci_api_key.pem && chmod 600 ~/.oci/oci_api_key.pem
                TF_VAR_image="$IMAGE" TF_VAR_ssh_public_key="$SSHPUB" scripts/deploy_cloud.sh oracle ''' + (params.DESTROY ? 'destroy' : 'apply')
            }
          }
        }
      }
    }
    stage('Private hypervisors') {
      when { beforeAgent true; expression { params.DEPLOY_MODE in ['private', 'hybrid'] } }
      agent { label 'onprem' }   // Jenkins agent running on the machine that owns the hypervisors
      steps {
        sh 'APP_IMAGE="$IMAGE" scripts/deploy_private.sh "$HYPERVISORS" ' + (params.DESTROY ? 'destroy' : 'up')
      }
    }
    stage('Kubernetes') {
      when { expression { params.DEPLOY_K8S && !params.DESTROY } }
      steps {
        withCredentials([file(credentialsId: 'kubeconfig', variable: 'KUBECONFIG')]) {
          sh '''
            sed "s#__IMAGE__#$IMAGE#" k8s/app.yaml | kubectl apply -f -
            kubectl rollout status deployment/hybrid-app --timeout=120s
          '''
        }
      }
    }
  }
  post { always { echo "Mode=${params.DEPLOY_MODE} Image=${env.IMAGE}" } }
}
