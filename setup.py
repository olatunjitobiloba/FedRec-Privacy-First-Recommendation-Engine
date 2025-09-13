
"""
FedRec: Privacy-First Recommendation Engine
===========================================

A federated learning system that improves engagement without centralizing personal data.
Aligned with Apple's privacy-first ecosystem strategy.

Author: Your Name
Email: your.email@example.com
GitHub: https://github.com/yourusername/FedRec-Privacy-First-Recommendation-Engine
"""

import os
import sys
from setuptools import setup, find_packages


if sys.version_info < (3, 8):
  sys.exit("FedRec requires Python 3.8 or higher")


def read_readme():
  """Read README.md for PyPI long description"""
  readme_path = os.path.join(os.path.dirname(__file__), 'README.md')
  try:
      with open(readme_path, 'r', encoding='utf-8') as f:
          return f.read()
  except FileNotFoundError:
      return "FedRec: Privacy-First Recommendation Engine using Federated Learning"


def read_requirements():
  """Read requirements.txt for dependencies"""
  req_path = os.path.join(os.path.dirname(__file__), 'requirements.txt')
  try:
      with open(req_path, 'r', encoding='utf-8') as f:
          return [line.strip() for line in f if line.strip() and not line.startswith('#')]
  except FileNotFoundError:
      return [
          'streamlit>=1.28.0',
          'pandas>=1.5.0',
          'numpy>=1.24.0',
          'matplotlib>=3.6.0',
          'torch>=2.0.0',
          'scikit-learn>=1.3.0',
          'plotly>=5.15.0',
      ]


def get_version():
  """Get version from package or set default"""
  try:
      from federated import __version__
      return __version__
  except ImportError:
      return "1.0.0"


dev_requirements = [
  'pytest>=7.0.0',
  'pytest-cov>=4.0.0',
  'black>=23.0.0',
  'flake8>=6.0.0',
  'mypy>=1.0.0',
  'jupyter>=1.0.0',
  'notebook>=6.5.0',
]


docs_requirements = [
  'sphinx>=5.0.0',
  'sphinx-rtd-theme>=1.2.0',
  'myst-parser>=0.18.0',
]

setup(

  name="fedrec",
  version=get_version(),
  author="Your Name", 
  author_email="your.email@example.com", 
  description="Privacy-First Recommendation Engine using Federated Learning",
  long_description=read_readme(),
  long_description_content_type="text/markdown",
   

  url="https://github.com/yourusername/FedRec-Privacy-First-Recommendation-Engine",
  project_urls={
      "Bug Reports": "https://github.com/yourusername/FedRec-Privacy-First-Recommendation-Engine/issues",
      "Source": "https://github.com/yourusername/FedRec-Privacy-First-Recommendation-Engine",
      "Documentation": "https://github.com/yourusername/FedRec-Privacy-First-Recommendation-Engine/blob/main/README.md",
      "Live Demo": "https://your-streamlit-app.streamlit.app",
  },
  

  packages=find_packages(exclude=['tests*', 'docs*', 'assets*']),
  package_dir={'': '.'},
  

  include_package_data=True,
  package_data={
      'fedrec': [
          'data/*.csv',
          'assets/*.png',
          'assets/*.gif',
      ],
  },
  

  install_requires=read_requirements(),
  extras_require={
      'dev': dev_requirements,
      'docs': docs_requirements,
      'all': dev_requirements + docs_requirements,
  },
  

  python_requires='>=3.8',
  

  classifiers=[

      'Development Status :: 4 - Beta',
      

      'Intended Audience :: Developers',
      'Intended Audience :: Science/Research',
      'Intended Audience :: Financial and Insurance Industry',
      

      'Topic :: Scientific/Engineering :: Artificial Intelligence',
      'Topic :: Software Development :: Libraries :: Python Modules',
      'Topic :: Security :: Cryptography',
      'Topic :: Internet :: WWW/HTTP :: Dynamic Content',
      

      'License :: OSI Approved :: MIT License',
      

      'Programming Language :: Python :: 3',
      'Programming Language :: Python :: 3.8',
      'Programming Language :: Python :: 3.9',
      'Programming Language :: Python :: 3.10',
      'Programming Language :: Python :: 3.11',
      'Programming Language :: Python :: 3.12',
      

      'Operating System :: OS Independent',
      

      'Framework :: Streamlit',
  ],
  

  keywords=[
      'federated-learning',
      'privacy',
      'machine-learning',
      'recommendation-system',
      'apple',
      'streamlit',
      'pytorch',
      'ai',
      'fintech',
      'differential-privacy',
      'gdpr',
      'ccpa',
  ],
  

  entry_points={
      'console_scripts': [
          'fedrec=app:main',
          'fedrec-train=scripts.train:main',
          'fedrec-evaluate=scripts.evaluate:main',
      ],
  },
  

  zip_safe=False,
  

  platforms=['any'],
  license='MIT',
  

  test_suite='tests',
  tests_require=[
      'pytest>=7.0.0',
      'pytest-cov>=4.0.0',
  ],
)