terraform {
  required_version = ">= 1.10"
  backend "s3" {
    key          = "hospital/eks.tfstate"
    region       = "ap-northeast-1"
    encrypt      = true
    use_lockfile = true
  }
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 5.100" }
  }
}
provider "aws" { region = "ap-northeast-1" }
variable "admin_cidr" {
  type = string
  validation {
    condition     = can(cidrnetmask(var.admin_cidr)) && endswith(var.admin_cidr, "/32")
    error_message = "Enter your trusted public IPv4 as a single /32."
  }
}
variable "kubernetes_version" { type = string }
module "vpc" {
  source               = "terraform-aws-modules/vpc/aws"
  version              = "5.21.0"
  name                 = "hms"
  cidr                 = "10.81.0.0/16"
  azs                  = ["ap-northeast-1a", "ap-northeast-1c"]
  public_subnets       = ["10.81.1.0/24", "10.81.2.0/24"]
  private_subnets      = ["10.81.10.0/24", "10.81.20.0/24"]
  enable_nat_gateway   = true
  single_nat_gateway   = true
  enable_dns_hostnames = true
  private_subnet_tags  = { "kubernetes.io/role/internal-elb" = "1" }
  public_subnet_tags   = { "kubernetes.io/role/elb" = "1" }
}
module "eks" {
  source                                   = "terraform-aws-modules/eks/aws"
  version                                  = "21.30.2"
  cluster_name                             = "hms"
  cluster_version                          = var.kubernetes_version
  cluster_endpoint_private_access          = true
  cluster_endpoint_public_access           = true
  cluster_endpoint_public_access_cidrs     = [var.admin_cidr]
  enable_cluster_creator_admin_permissions = true
  cluster_enabled_log_types                = ["api", "audit", "authenticator", "controllerManager", "scheduler"]
  cloudwatch_log_group_retention_in_days   = 7
  create_kms_key                           = true
  enable_kms_key_rotation                  = true
  cluster_encryption_config                = { resources = ["secrets"] }
  vpc_id                                   = module.vpc.vpc_id
  subnet_ids                               = module.vpc.private_subnets
  cluster_addons = {
    coredns                = {}
    kube-proxy             = {}
    vpc-cni                = { before_compute = true, configuration_values = jsonencode({ enableNetworkPolicy = "true" }) }
    eks-pod-identity-agent = { before_compute = true }
    aws-ebs-csi-driver     = {}
  }
  eks_managed_node_groups = {
    general = {
      min_size       = 2
      desired_size   = 2
      max_size       = 4
      instance_types = ["t3.large"]
      ami_type       = "AL2023_x86_64_STANDARD"
      block_device_mappings = {
        xvda = { device_name = "/dev/xvda", ebs = { volume_size = 40, volume_type = "gp3", encrypted = true, delete_on_termination = true } }
      }
    }
  }
}
resource "aws_iam_role" "ebs" {
  name_prefix        = "hms-ebs-"
  assume_role_policy = jsonencode({ Version = "2012-10-17", Statement = [{ Effect = "Allow", Principal = { Service = "pods.eks.amazonaws.com" }, Action = ["sts:AssumeRole", "sts:TagSession"] }] })
}
resource "aws_iam_role_policy_attachment" "ebs" {
  role       = aws_iam_role.ebs.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonEBSCSIDriverPolicy"
}
resource "aws_eks_pod_identity_association" "ebs" {
  cluster_name    = module.eks.cluster_name
  namespace       = "kube-system"
  service_account = "ebs-csi-controller-sa"
  role_arn        = aws_iam_role.ebs.arn
}
resource "aws_ecr_repository" "app" {
  name                 = "hms"
  image_tag_mutability = "IMMUTABLE"
  image_scanning_configuration { scan_on_push = true }
  encryption_configuration { encryption_type = "KMS" }
}
output "repository" { value = aws_ecr_repository.app.repository_url }
