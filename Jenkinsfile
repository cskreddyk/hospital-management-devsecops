pipeline {
 agent { label 'hms-build' }
 options { disableConcurrentBuilds(); timeout(time: 60, unit: 'MINUTES') }
 stages {
  stage('Tests and manifests') {
   steps { sh '''
     python3 -m unittest discover -s tests
     helm lint helm/hms
     kubectl kustomize k8s/dev >/dev/null
     terraform -chdir=terraform/eks init -backend=false
     terraform -chdir=terraform/eks validate
   ''' }
  }
  stage('Quality') {
   steps {
    withSonarQubeEnv('hms-sonar') { sh 'sonar-scanner' }
    timeout(time: 10, unit: 'MINUTES') { waitForQualityGate abortPipeline: true }
   }
  }
  stage('Security approval') {
   steps { withCredentials([file(credentialsId:'hms-reviewed-evidence',variable:'HMS_EVIDENCE')]) { sh 'python3 security/evidence.py' }
    input message: 'Confirm reviewed secret, IaC, image and application reports for this revision', submitter: 'hms-reviewers' }
  }
  stage('Publish signed build') {
   steps {
    withCredentials([file(credentialsId:'hms-signing-key',variable:'COSIGN_KEY'),string(credentialsId:'hms-signing-password',variable:'COSIGN_PASSWORD')]) {
     sh 'bash scripts/publish.sh'
    }
    archiveArtifacts artifacts: 'reports/*', fingerprint: true
   }
  }
  stage('QA') { steps { sh 'bash scripts/deploy.sh hms-qa "$(cat reports/image)"' } }
  stage('Promote') {
   steps {
    input message:'Check QA smoke tests, monitoring and change approval', submitter:'hms-reviewers'
    sh 'bash scripts/deploy.sh hms-prod "$(cat reports/image)"'
   }
  }
 }
}
