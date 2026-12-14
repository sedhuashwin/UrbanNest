import os
import tempfile
os.environ['DATABASE_URL']=os.getenv('TEST_DATABASE_URL','sqlite:///'+tempfile.mkdtemp()+'/test.db')
