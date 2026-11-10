import jenkins.model.Jenkins
import jenkins.model.JenkinsLocationConfiguration
import hudson.security.HudsonPrivateSecurityRealm
import hudson.security.FullControlOnceLoggedInAuthorizationStrategy
import com.cloudbees.plugins.credentials.CredentialsScope
import com.cloudbees.plugins.credentials.SystemCredentialsProvider
import com.cloudbees.plugins.credentials.domains.Domain
import com.cloudbees.plugins.credentials.impl.UsernamePasswordCredentialsImpl
import org.jenkinsci.plugins.plaincredentials.impl.StringCredentialsImpl
import hudson.util.Secret
import org.jenkinsci.plugins.github.config.GitHubPluginConfig
import org.jenkinsci.plugins.github.config.HookSecretConfig
import org.jenkinsci.plugins.workflow.job.WorkflowJob
import org.jenkinsci.plugins.workflow.cps.CpsScmFlowDefinition
import hudson.plugins.git.GitSCM
import hudson.plugins.git.UserRemoteConfig
import hudson.plugins.git.BranchSpec

// Bootstrap only a new dedicated instance. Existing credentials are left alone.
def j = Jenkins.get()
def marker = new File(j.rootDir, '.facility-initialized')
if (!marker.exists()) {
    def realm = new HudsonPrivateSecurityRealm(false)
    realm.createAccount('admin', new File('/run/secrets/admin_password').text.trim())
    j.setSecurityRealm(realm)
    def strategy = new FullControlOnceLoggedInAuthorizationStrategy()
    strategy.setAllowAnonymousRead(false)
    j.setAuthorizationStrategy(strategy)
    j.setNumExecutors(1)
    j.setLabelString('facility-docker')
    j.setSlaveAgentPort(-1)
    def store = SystemCredentialsProvider.getInstance().getStore()
    if (!store.getCredentials(Domain.global()).any { it.id == 'github-cloud-midterm' })
    store.addCredentials(Domain.global(), new UsernamePasswordCredentialsImpl(
        CredentialsScope.GLOBAL, 'github-cloud-midterm', 'Private repository checkout',
        System.getenv('GITHUB_LOGIN'), new File('/run/secrets/github_token').text.trim()))
    if (!store.getCredentials(Domain.global()).any { it.id == 'github-webhook-secret' })
    store.addCredentials(Domain.global(), new StringCredentialsImpl(
        CredentialsScope.GLOBAL, 'github-webhook-secret', 'GitHub HMAC webhook verification',
        Secret.fromString(new File('/run/secrets/webhook_secret').text.trim())))
    def config = j.getDescriptorByType(GitHubPluginConfig.class)
    config.setHookSecretConfigs([new HookSecretConfig('github-webhook-secret', 'SHA256')])
    config.save()
    JenkinsLocationConfiguration.get().setUrl('http://localhost:18082/')
    def job = j.createProject(WorkflowJob.class, 'cloud-midterm')
    def scm = new GitSCM(
        [new UserRemoteConfig('https://github.com/arelardya/cloud-computing-midterm.git', null, null, 'github-cloud-midterm')],
        [new BranchSpec('*/main')], false, [], null, null, [])
    def definition = new CpsScmFlowDefinition(scm, 'Jenkinsfile')
    definition.setLightweight(true)
    job.setDefinition(definition)
    job.setDescription('Group B — Facility Issue Reporting; deploy main with five verified stages.')
    job.save()
    j.save()
    marker.text = 'initialized\n'
    println('Facility Jenkins initialized with authenticated access and main-branch pipeline.')
}
